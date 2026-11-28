"""ml_linear: leave-one-month-out cross-validation INSIDE the found half (7 May - 16 Oct 2026).

Model: one ridge (or logistic) per time-of-day block on the direction-mirrored stack (CE rows: features; PE rows: the
mirrored features), target = the champion-ladder result of buying there (from build_labels, priced by the arena's own
functions). Feature selection by stability: within the TRAINING months only, a feature is kept when its correlation
with the target has the same sign in all but at most one month and |mean corr| >= cmin.
Strategy from the predictions: at each minute, if flat and the better side's prediction clears the block's
threshold (a quantile of the training predictions), buy that side; one position at a time, cool 60 s, the result and
exit second from the label table (exactly what arena.run_day would give for a minute-grid signal)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import feats as FT

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = {"B1": (5, 44), "B2": (45, 134), "B3": (135, 254), "B4": (255, 344)}
BASE = FT.SIGNED + FT.UNSIGNED


def add_derived(F):
    F = F.copy()
    for k in ("m15", "m30", "m60"):
        F[k + "sq"] = F[k] * np.abs(F[k])
    # signed x unsigned interactions: a move weighted by how efficiently it was made (trend quality)
    F["t15"] = F["m15"] * F["er20"]
    F["t30"] = F["m30"] * F["er20"]
    F["t60"] = F["m60"] * F["er60"]
    F["pe20"] = F["pos20"] * F["er20"]
    F["dpe"] = F["dpos"] * F["er60"]
    return F


DER = ["m15sq", "m30sq", "m60sq", "t15", "t30", "t60", "pe20", "dpe"]


def load(split="found", expiry=False):
    T = pd.read_parquet(os.path.join(HERE, f"labels_{split}.parquet"))
    T = T[T.expiry == expiry].reset_index(drop=True)
    T["month"] = T.day.str[:7]
    return T


def stack(T, feats, clip=(-20, 60)):
    A = add_derived(T)
    B = add_derived(FT.mirror(T))
    for c in DER:
        B[c] = -A[c]
    xa = A[feats].to_numpy(float); xb = B[feats].to_numpy(float)
    X = np.vstack([xa, xb])
    side = np.r_[np.ones(len(T)), -np.ones(len(T))]
    y = np.r_[T.CE_ret.to_numpy(float), T.PE_ret.to_numpy(float)]
    if clip:
        y = np.clip(y, *clip)
    meta = pd.concat([T[["day", "month", "minute", "i"]]] * 2, ignore_index=True)
    return X, y, side, meta


def stable(X, y, months, cmin=0.02, allow=1):
    keep = []
    um = sorted(set(months))
    for j in range(X.shape[1]):
        cs = []
        for m in um:
            k = (months == m) & np.isfinite(X[:, j]) & np.isfinite(y)
            if k.sum() < 50 or np.nanstd(X[k, j]) == 0:
                cs.append(0.0); continue
            cs.append(np.corrcoef(X[k, j], y[k])[0, 1])
        cs = np.array(cs)
        s = np.sign(np.mean(cs))
        if np.sum(np.sign(cs) != s) <= allow and abs(np.mean(cs)) >= cmin:
            keep.append(j)
    return keep


class Ridge:
    def __init__(self, alpha=50.0):
        self.alpha = alpha

    def fit(self, X, y):
        X = np.where(np.isfinite(X), X, np.nan)
        self.mu = np.nanmean(X, 0); self.sd = np.nanstd(X, 0); self.sd[self.sd == 0] = 1
        Z = np.nan_to_num((X - self.mu) / self.sd)
        Z = np.clip(Z, -4, 4)
        k = np.isfinite(y)
        Z, yy = Z[k], y[k]
        self.b0 = yy.mean()
        n = len(yy)
        self.w = np.linalg.solve(Z.T @ Z / n + self.alpha / n * np.eye(Z.shape[1]) * 1.0 + 1e-9 * np.eye(Z.shape[1]), Z.T @ (yy - self.b0) / n)
        return self

    def predict(self, X):
        Z = np.clip(np.nan_to_num((X - self.mu) / self.sd), -4, 4)
        return self.b0 + Z @ self.w


class Logit:
    def __init__(self, alpha=1.0):
        self.alpha = alpha

    def fit(self, X, y):
        X = np.where(np.isfinite(X), X, np.nan)
        self.mu = np.nanmean(X, 0); self.sd = np.nanstd(X, 0); self.sd[self.sd == 0] = 1
        Z = np.clip(np.nan_to_num((X - self.mu) / self.sd), -4, 4)
        k = np.isfinite(y)
        Z, t = Z[k], (y[k] > 0).astype(float)
        Z1 = np.c_[np.ones(len(Z)), Z]
        w = np.zeros(Z1.shape[1])
        lam = self.alpha * np.eye(Z1.shape[1]); lam[0, 0] = 0
        for _ in range(25):
            p = 1 / (1 + np.exp(-np.clip(Z1 @ w, -30, 30)))
            g = Z1.T @ (p - t) + lam @ w
            H = (Z1 * (p * (1 - p))[:, None]).T @ Z1 + lam
            st = np.linalg.solve(H, g)
            w -= st
            if np.abs(st).max() < 1e-6:
                break
        self.w = w
        return self

    def predict(self, X):
        Z = np.clip(np.nan_to_num((X - self.mu) / self.sd), -4, 4)
        return 1 / (1 + np.exp(-np.clip(np.c_[np.ones(len(Z)), Z] @ self.w, -30, 30)))


def simulate(T, pce, pse, thr, cool=60):
    """per day: minute by minute, flat and best prediction > thr[block] -> trade (label result). Returns trades df."""
    rows = []
    blk = np.zeros(len(T), int)
    for n, (b, (a, z)) in enumerate(BLOCKS.items()):
        blk[(T.minute >= a) & (T.minute <= z)] = n
    th = np.array([thr.get(b, np.inf) for b in BLOCKS])[blk]
    pce = np.asarray(pce, float); pse = np.asarray(pse, float)
    best = np.fmax(pce, pse)
    cand = np.flatnonzero(best > th)
    if not len(cand):
        return pd.DataFrame(rows)
    day = T.day.to_numpy(); ii = T.i.to_numpy(); mi = T.minute.to_numpy()
    cr, pr = T.CE_ret.to_numpy(), T.PE_ret.to_numpy(); co, po = T.CE_out.to_numpy(), T.PE_out.to_numpy()
    cur, free = None, -1
    for n in cand:
        if day[n] != cur:
            cur, free = day[n], -1
        if ii[n] < free:
            continue
        ce = bool(pce[n] >= pse[n]) or bool(np.isnan(pse[n]))
        ret = cr[n] if ce else pr[n]
        if not np.isfinite(ret):
            continue
        out = co[n] if ce else po[n]
        rows.append(dict(day=day[n], i=int(ii[n]), minute=int(mi[n]), side="CE" if ce else "PE", ret=float(ret), i_out=float(out)))
        free = out + cool
    return pd.DataFrame(rows)


def score(tr, days):
    if not len(tr):
        return dict(trades=0, per_day=0, day_sum=0.0, t=np.nan, per_trade=np.nan, win=np.nan)
    dd = tr.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
    sd = dd.std(ddof=1)
    return dict(trades=len(tr), per_day=round(len(tr) / len(days), 2), day_sum=round(dd.sum(), 1),
                t=round(dd.mean() / (sd / np.sqrt(len(dd))), 2) if sd > 0 else np.nan,
                per_trade=round(tr.ret.mean(), 2), win=round(100 * (tr.ret > 0).mean(), 1))


# ── small rule lists: robust subgroup discovery on the mirrored stack ──────────────────────────────────────────────
def _cond_mask(X, cond):
    j, op, t = cond
    with np.errstate(invalid="ignore"):
        return (X[:, j] >= t) if op == ">=" else (X[:, j] <= t)


def _robust(y, months, mask, min_frac=0.01):
    """worst month's mean of y where mask holds (months with too few rows count as 0) and the overall mean."""
    if mask.sum() < min_frac * len(y):
        return -np.inf, np.nan, 0
    ms = []
    for m in np.unique(months):
        k = mask & (months == m)
        ms.append(np.nanmean(y[k]) if k.sum() >= 20 else 0.0)
    return float(np.min(ms)), float(np.nanmean(y[mask])), int(mask.sum())


def rule_fit(X, y, months, ps=(0.8, 0.9, 0.95), depth=2, n_rules=2, min_frac=0.01, gain=0.3):
    """greedy rule list: each rule a conjunction of <= depth threshold conditions, chosen to maximise the WORST
    training month's mean result; a further condition is added only if it lifts that worst month by >= gain points."""
    cands = []
    for j in range(X.shape[1]):
        col = X[:, j]; f = np.isfinite(col)
        if f.sum() < 100:
            continue
        for p in ps:
            cands.append((j, ">=", float(np.quantile(col[f], p))))
            cands.append((j, "<=", float(np.quantile(col[f], 1 - p))))
    rules = []
    covered = np.zeros(len(y), bool)
    for _ in range(n_rules):
        conj = []; mask = ~covered; cur = -np.inf
        for _d in range(depth):
            best = None
            for c in cands:
                mk = mask & _cond_mask(X, c)
                w, mu, n = _robust(y, months, mk, min_frac)
                if best is None or w > best[0]:
                    best = (w, c, mk, mu, n)
            if best is None or best[0] < cur + (gain if conj else 0) :
                break
            cur = best[0]; conj.append(best[1]); mask = best[2]
        if not conj or cur <= 0:
            break
        rules.append(dict(conds=conj, worst=cur, mean=_robust(y, months, mask, min_frac)[1], n=int(mask.sum())))
        covered |= mask
    return rules


def rule_predict(X, rules):
    s = np.full(len(X), -np.inf)
    for r in rules:
        mk = np.ones(len(X), bool)
        for c in r["conds"]:
            mk &= _cond_mask(X, c)
        s = np.where(mk & (r["worst"] > s), r["worst"], s)
    return s


def stack_m(T, feats, mfeats, clip=(-20, 60)):
    """price features (mirrored) + captured-data features (mirrored by feats.m_mirror)."""
    A = add_derived(T); B = add_derived(FT.mirror(T))
    for c in DER:
        B[c] = -A[c]
    Am = FT.m_prep(T); Bm = FT.m_mirror(Am)
    xa = np.c_[A[feats].to_numpy(float), Am[mfeats].to_numpy(float)]
    xb = np.c_[B[feats].to_numpy(float), Bm[mfeats].to_numpy(float)]
    X = np.vstack([xa, xb])
    side = np.r_[np.ones(len(T)), -np.ones(len(T))]
    y = np.r_[T.CE_ret.to_numpy(float), T.PE_ret.to_numpy(float)]
    if clip:
        y = np.clip(y, *clip)
    meta = pd.concat([T[["day", "month", "minute", "i"]]] * 2, ignore_index=True)
    return X, y, side, meta
