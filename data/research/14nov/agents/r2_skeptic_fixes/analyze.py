"""r2_skeptic_fixes: score the pass (run_pass.py) and apply the skeptics' bar. Written BEFORE the pass finished.

PRE-REGISTERED BAR (each idea, on its primary day type; normal days for all six, expiry reported as secondary for the
three ideas that also trade expiry):
  (A) time-matched random null at the same trade rate: per session the null takes exactly the idea's executed trade
      count; entry minutes are drawn from the idea's OWN pooled entry-minute distribution (all three splits, that day
      type) plus a uniform jitter of +-5 minutes, clipped to the idea's entry range; sides are a coin with the idea's
      pooled call share (a coin, not the day's own sides, so the null cannot inherit the day's direction); each null
      book runs one position at a time with the default ladder from the label bank (the arena-priced result of a
      single trade at every minute end, identical to arena.run_day for a minute-end signal; checked below);
      rejection-resampled until the executed count matches. 1000 null books. PASS on a split when the idea's day_sum
      is at or above the null's 80th percentile (one-sided p <= 0.20); the idea must pass found, judged AND window.
  (B) delays: the same signals shifted +30 s and +120 s through arena.run_day must keep day_sum > 0 on found, judged
      AND window.
  (C) concentration: the 5 best trades (found + judged + window) must carry < 50 % of the combined day_sum (removal:
      the day_sum lost when those 5 trades are deleted, over the combined day_sum); a combined day_sum <= 0 fails.
  Overall PASS = A and B and C.
CUSUM series choice (item 1), outcome-blind: of cv_white and cv_s60 the primary is the one whose normal-day signal
rate (signals per session) varies least across found / judged / window (max/min ratio); decided from counts only."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ML = r"D:\ApexOptions\data\research\14nov\agents\ml_linear"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "r2_skeptic_fixes"
NSEED = int(os.environ.get("NSEED", "1000"))
SPL = ("found", "judged", "window")
IDEAS = {"cv_white": ("normal", "expiry"), "cv_s60": ("normal", "expiry"), "s10_zunion": ("normal", "expiry"),
         "mlA_causal": ("normal",), "pushfade_k27_d10": ("normal",), "rx30": ("normal",)}
NOTE = {"cv_white": "item 1: CUSUM flip vote h 5-7 on AR(1)-whitened 15-s innovations",
        "cv_s60": "item 1 alt: CUSUM flip vote h 5-7 on 60-s sampled returns",
        "s10_zunion": "item 2: S10 fade 09:45-13:00, union over z 0.15-0.25",
        "mlA_causal": "item 3: ml_A refit each morning on trailing 20 normal sessions, pred > 0",
        "pushfade_k27_d10": "item 4: micro_1s push fade K27 d10 re-scored",
        "rx30": "item 4: reentry rx30 re-scored"}
RECORD = os.environ.get("RECORD", "1") == "1"
SKIPREC = set(os.environ.get("SKIPREC", "").split(","))      # variants already recorded by an interrupted run


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DD = {(sp, typ): ddays(sp, typ) for sp in SPL for typ in ("normal", "expiry")}
TR = pd.read_parquet(os.path.join(HERE, "pass_trades.parquet"))
CNT = pd.read_parquet(os.path.join(HERE, "pass_counts.parquet"))
C = arena.champion_trades()


def day_ret(r):
    return 100 * (np.prod(1 + np.asarray(r) / 100) - 1)


def stats_row(T, sp, typ):
    days = DD[(sp, typ)]
    Tt = T[T.day.isin(days) & (T.split == sp)] if len(T) else T
    s = arena.stats(Tt, days)
    Ct = C[C.day.isin(days)]
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    sc, sb = arena.stats(Ct, days), arena.stats(both, days)
    s.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), pooled_trades=sb.get("trades", 0),
             pooled_day_sum=sb.get("day_sum", 0), pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
    return s


# ── label bank ──────────────────────────────────────────────────────────────────────────────────────────────────
cols = ["day", "minute", "CE_ret", "CE_out", "PE_ret", "PE_out"]
L = pd.concat([pd.read_parquet(os.path.join(ML, "labels_found.parquet"), columns=cols)]
              + [pd.read_parquet(os.path.join(HERE, f"labels_{sp}.parquet"), columns=cols) for sp in ("judged", "window")
                 if os.path.exists(os.path.join(HERE, f"labels_{sp}.parquet"))], ignore_index=True)
BANK = {}
for d, g in L.groupby("day"):
    g = g.sort_values("minute")
    a = np.full((345, 4), np.nan)
    a[g.minute.to_numpy()] = g[["CE_ret", "CE_out", "PE_ret", "PE_out"]].to_numpy(float)
    BANK[d] = a
print("label bank sessions", len(BANK))


def bank_check(T):
    """label bank vs arena.run_day on minute-end signals of the idea itself (delay 0)."""
    x = T[(T.delay == 0) & (((T.i_in - 1 - 59) % 60) == 0)]
    ok = n = 0
    for r in x.itertuples():
        a = BANK.get(r.day)
        if a is None:
            continue
        m = (r.i_in - 1 - 59) // 60
        if not (5 <= m <= 344):
            continue
        v = a[m, 0 if r.side == "CE" else 2]
        if np.isfinite(v):
            n += 1; ok += abs(v - r.ret) < 1e-6
    return n, ok


def null_books(T0, typ, nseed=NSEED, base_seed=7):
    """T0: the idea's delay-0 trades of that day type, all splits. Returns {split: array(nseed) of day_sum}."""
    m_all = np.clip(((T0.i_in.to_numpy() - 1 - 59) / 60.0).round().astype(int), 5, 344)
    lo, hi = int(m_all.min()), int(m_all.max())
    pce = float((T0.side == "CE").mean())
    cnt = T0.groupby("day").size()
    t1 = (arena.EXP if typ == "expiry" else arena.NORM)["t1"]
    rng = np.random.default_rng(base_seed)
    out = {sp: np.zeros(nseed) for sp in SPL}
    short = 0
    TRY = 60
    for sp in SPL:
        days = [d for d in DD[(sp, typ)] if d in cnt.index]
        for d in days:
            n = int(cnt[d]); a = BANK.get(d)
            if a is None:
                short += 1
                continue
            # vectorised: nseed x TRY candidate books of n entries each; per null book keep the FIRST try with the
            # largest executed count (the loop rule: stop at the first try that executes all n)
            B = nseed * TRY
            mm = np.sort(np.clip(rng.choice(m_all, (B, n)) + rng.integers(-5, 6, (B, n)), lo, hi), axis=1)
            ce = rng.random((B, n)) < pce
            r = np.where(ce, a[mm, 0], a[mm, 2]); o = np.where(ce, a[mm, 1], a[mm, 3])
            free = np.full(B, float(arena.NORM["t0"])); k = np.zeros(B, int); lg = np.zeros(B)
            for j in range(n):
                i = 60.0 * mm[:, j] + 59
                ok = (i >= free) & (i <= t1) & np.isfinite(r[:, j])
                k += ok
                lg += np.where(ok, np.log1p(np.where(ok, r[:, j], 0.0) / 100.0), 0.0)
                free = np.where(ok, o[:, j] + 60, free)
            k = k.reshape(nseed, TRY); lg = lg.reshape(nseed, TRY)
            pick = np.argmax(k, axis=1)
            out[sp] += 100 * np.expm1(lg[np.arange(nseed), pick])
    return out, pce, (lo, hi), short


res = {}; allR = []
cnt_norm = CNT[~CNT.expiry]
rcols = [c for c in ("f1_raw15_h6", "cv_white", "cv_s60", "s10_zunion", "mlA_causal", "pushfade_k27_d10", "rx30") if c in CNT]
rate = cnt_norm.groupby("split")[rcols].mean().round(2)
print("signals per normal session by split\n", rate.to_string())
ratio = {k: float(rate[k].max() / max(rate[k].min(), 1e-9)) for k in ("f1_raw15_h6", "cv_white", "cv_s60")}
cv_primary = "cv_white" if ratio["cv_white"] <= ratio["cv_s60"] else "cv_s60"
print("firing-rate max/min across splits", {k: round(v, 2) for k, v in ratio.items()}, "-> item-1 primary:", cv_primary)

only = os.environ.get("ONLY")
for name, typs in IDEAS.items():
    if only and name not in only.split(","):
        continue
    T = TR[TR.variant == name]
    n, ok = bank_check(T)
    print(f"\n=== {name}  (bank check: {ok}/{n} minute-end trades identical)", flush=True)
    for dl in (0, 30, 120):
        Td = T[T.delay == dl]
        rows = [dict(idea=f"{name}" + (f"_d{dl}" if dl else ""), split=sp, days=typ, **stats_row(Td, sp, typ)) for sp in SPL for typ in typs]
        R = pd.DataFrame(rows)
        if RECORD and name not in SKIPREC:
            arena.record(THEME, R.idea.iloc[0], R, NOTE[name] + (f" (delay +{dl} s)" if dl else ""))
        R["delay"] = dl
        allR.append(R)
        arena.report(R)
    for typ in typs:
        T0 = T[(T.delay == 0)]
        T0 = T0[T0.day.isin(sum((DD[(sp, typ)] for sp in SPL), []))]
        if not len(T0):
            continue
        nb, pce, rngm, short = null_books(T0, typ)
        r = dict(idea=name, days=typ, pce=round(pce, 3), minutes=rngm, bank_missing=short)
        for sp in SPL:
            idea = stats_row(T0, sp, typ).get("day_sum", 0.0)
            nd = nb[sp]
            r[sp] = dict(idea=idea, null_mean=round(float(nd.mean()), 1), null_sd=round(float(nd.std()), 1),
                         p80=round(float(np.quantile(nd, 0.8)), 1), pctile=round(100 * float((nd < idea).mean()), 1),
                         z=round(float((idea - nd.mean()) / nd.std()), 2) if nd.std() > 0 else None)
        for dl in (30, 120):
            Td = T[T.delay == dl]
            r[f"d{dl}"] = {sp: stats_row(Td, sp, typ).get("day_sum", 0.0) for sp in SPL}
        tot = sum(stats_row(T0, sp, typ).get("day_sum", 0.0) for sp in SPL)
        top = T0.nlargest(5, "ret")
        Tr = T0.drop(top.index)
        rem = sum(stats_row(Tr, sp, typ).get("day_sum", 0.0) for sp in SPL)
        r["combined_day_sum"] = round(tot, 1); r["without_top5"] = round(rem, 1)
        r["top5_share"] = round(100 * (tot - rem) / tot, 1) if tot > 0 else None
        r["top5"] = top[["day", "split", "side", "ret"]].round(1).to_dict("records")
        A = bool(all(r[sp]["pctile"] >= 80 for sp in SPL))
        B = bool(all(r[f"d{dl}"][sp] > 0 for dl in (30, 120) for sp in SPL))
        Cc = bool(r["top5_share"] is not None and r["top5_share"] < 50)
        r.update(A_null=A, B_delay=B, C_conc=Cc, PASS=bool(A and B and Cc))
        res[f"{name}|{typ}"] = r
        print(json.dumps({k: v for k, v in r.items() if k != "top5"}, default=str), flush=True)
        print("top5", r["top5"], flush=True)

pd.concat(allR, ignore_index=True).to_csv(os.path.join(HERE, "results_all.csv" if not only else "results_part.csv"), index=False)
json.dump(dict(res=res, rate=rate.to_dict(), ratio=ratio, cv_primary=cv_primary),
          open(os.path.join(HERE, "verdicts.json" if not only else "verdicts_part.json"), "w"), indent=1, default=str)
