"""arena_patch: the PROPOSED fixes for arena.py, written as drop-in functions (r2_harness_fix, 14 Nov 2026).

Nothing here edits arena.py. Each function either reproduces arena exactly (switches off) or applies one fix, so a
defect's size is measured by running the same signals both ways (h02_rescore.py) and the run owner can paste the
pieces into arena.py (see arena_fix.patch).

  memo_price(D, K, side, mode, iv_mode, pc)   (day, K, side, mode, iv_mode, pc, fwd fingerprint) price memo, bounded
  realiv_series_v2(D, K, side, iv_mode, pc)   iv_mode "interp" (arena today: toward minute m's close, up to 59 s ahead),
                                              "zoh" (the last COMPLETED minute's IV, causal), "lag60" (interp delayed one
                                              minute, causal and smooth); pc=True: the strike's call/put averaged IV
                                              (cancels the stale-close bias and the forward/basis error to first order)
  run_day_v2(ctx, sigs, ...)                  arena.run_day plus: fallback="model" prices a contract outside the
                                              downloaded strikes on the model (and advances 'free') instead of silently
                                              dropping it; exits["ext"] callable exit hook(s); a drop log
  pool_priority(ctx, champ, idea_sigs, ...)   the champion-priority account: the idea buys only while the champion is
                                              flat and is sold (PREEMPT) the second a champion trade fills
  basis_causal(day)                           the futures-spot basis from the first 5 minutes (known by 09:20)
  meta_spot(day)                              pc / ph / pl / gap in the forward's (spot) coordinates
"""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

N = FL.N
HALF = arena.HALF


# ── (memo) one price per (day, contract, pricing) ─────────────────────────────────────────────────────────────────
_PM = {}
_PM_DAYS = []
MEMO_DAYS = 2


def _fp(D):
    f = D["fwd"]
    return (D["day"], float(np.nansum(f[::997])), int(np.isfinite(f).sum()))     # cheap fingerprint of the forward


def memo_price(D, K, side, mode, iv_mode="interp", pc=False, fallback=None):
    """arena._price with a bounded memo. fallback="model": a realiv day whose contract has no minute history is priced
    on the model option (how = "model_fb") instead of returning None."""
    key = (_fp(D), float(K), side, mode, iv_mode, pc)
    if key not in _PM:
        day = D["day"]
        if day not in _PM_DAYS:
            _PM_DAYS.append(day)
            while len(_PM_DAYS) > MEMO_DAYS:
                old = _PM_DAYS.pop(0)
                for k in [k for k in _PM if k[0][0] == old]:
                    del _PM[k]
        if mode == "realiv":
            s = realiv_series_v2(D, K, side, iv_mode, pc)
            _PM[key] = (s, "realiv") if s is not None else (None, None)
        else:
            _PM[key] = (arena.model_series(D, K, side), "model")
    px, how = _PM[key]
    if px is None and fallback == "model":
        return arena.model_series(D, K, side), "model_fb"
    return px, how


# ── (e) causal real-IV ────────────────────────────────────────────────────────────────────────────────────────────
_GRID = {}
_IVM = {}


def grids(day):
    """every option contract's 1-minute close grid for the day in one pass (= s44_wxfeat.minute_grid per key, which
    re-parses the whole day's datetimes on every call: 60 ms a contract)."""
    if day not in _GRID:
        while len(_GRID) >= MEMO_DAYS:
            old = next(iter(_GRID)); _GRID.pop(old)
            for k in [k for k in _IVM if k[0][0] == old]:
                del _IVM[k]
        wx = arena._wx(day)
        if wx is None:
            _GRID[day] = None
        else:
            w = wx[wx.what.str.startswith("opt:")]
            t = pd.to_datetime(w.datetime)
            m = ((t.dt.hour * 60 + t.dt.minute) - 555).to_numpy()
            ok = (m >= 0) & (m < 375)
            G = {}
            what = w.what.to_numpy(); cl = w.close.to_numpy(float)
            for key, idx in pd.Series(np.arange(len(w))).groupby(what).indices.items():
                idx = np.sort(idx); idx = idx[ok[idx]]
                out = np.full(375, np.nan)
                out[m[idx]] = cl[idx]
                G[key] = pd.Series(out).ffill().to_numpy()
            _GRID[day] = G
    return _GRID[day]


def _ivm(D, K, side):
    """per-minute IV of contract (K, side) from its 1-minute closes (arena's own solve), NaN where unsolved, or None."""
    k2 = (_fp(D), float(K), side)
    if k2 in _IVM:
        return _IVM[k2]
    G = grids(D["day"])
    key = f"opt:{int(K)}:{'call' if side == 'CE' else 'put'}"
    if G is None or key not in G or not np.isfinite(G[key]).any():
        _IVM[k2] = None
        return None
    c = G[key]
    fw = FL._ffill0(D["fwd"])
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    with np.errstate(all="ignore"):
        _IVM[k2] = FL.iv_of(fw[ends], float(K), D["T"][ends], c, side == "CE")
    return _IVM[k2]


def realiv_series_v2(D, K, side, iv_mode="interp", pc=False):
    ivm = _ivm(D, K, side)
    if ivm is None:
        return None
    if pc:
        other = _ivm(D, K, "PE" if side == "CE" else "CE")
        if other is not None:
            both = np.vstack([ivm, other])
            ok = np.isfinite(both).all(0)
            ivm = np.where(ok, np.nanmean(both, 0), ivm)                   # the strike's call/put mean where both exist
    ivm = pd.Series(ivm).ffill().bfill().to_numpy()                         # (bfill: as arena; see finding f)
    if not np.isfinite(ivm).any():
        return None
    ends = np.minimum(np.arange(375) * 60 + 59, N - 1)
    s = np.arange(N)
    if iv_mode == "interp":                                                 # arena today
        iv = np.interp(s, ends, ivm)
    elif iv_mode == "zoh":                                                  # the last completed minute (end <= s)
        k = np.clip((s - 59) // 60, 0, 374)
        iv = ivm[k]
    elif iv_mode == "lag60":                                                # interp, one minute later (causal)
        iv = np.interp(s, ends + 60, ivm)
    else:
        raise ValueError(iv_mode)
    fw = FL._ffill0(D["fwd"])
    with np.errstate(all="ignore"):
        return FL.b76(fw, float(K), D["T"], np.maximum(iv, 0.01), side == "CE")


# ── (b, hook) run_day with a fallback, an exit hook and a drop log ────────────────────────────────────────────────
KEYS = ("sl", "trail", "hold", "floor", "ptrail", "tp", "dt", "cool")


def _ext_of(ex):
    fs = []
    if ex.get("stall"):
        import fam
        fs.append(fam.stall(*ex["stall"]))
    h = ex.get("ext")
    if h is not None:
        fs += list(h) if isinstance(h, (list, tuple)) else [h]
    if not fs:
        return None
    if len(fs) == 1:
        return fs[0]

    def comb(c):                                                            # first firing hook wins (one mask)
        best, name = None, None
        for f in fs:
            r = f(c)
            if r is None:
                continue
            w = np.flatnonzero(r[1])
            if len(w) and (best is None or w[0] < best):
                best, name = int(w[0]), r[0]
        if best is None:
            return None
        m = np.zeros(c["L"], bool); m[best] = True
        return (name, m)
    return comb


def contract(ctx, D, i, side, P, mode, price, cache):
    K = arena.pick_strike(D, i, side, P["dt"])
    if K is None:
        return None, None, "no_strike"
    key = (K, side)
    if key not in cache:
        px, how = price(D, K, side, mode)
        if px is None:
            cache[key] = None
        else:
            o = np.full((N, 1, 2, 2), np.nan, np.float32)
            c = 0 if side == "CE" else 1
            o[:, 0, c, 0] = px * (1 - HALF); o[:, 0, c, 1] = px * (1 + HALF)
            Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
            cache[key] = (Dm, how)
    if cache[key] is None:
        return K, None, "no_minute_history"
    return K, cache[key], None


def run_day_v2(ctx, sigs, mode=None, price=None, fallback=None, log=None, D=None):
    """arena.run_day, identical when price is arena's and fallback is None; log (a list) receives every signal that
    passed the 'free' check but bought nothing, with the reason. D: an alternative session dict (basis test)."""
    D = ctx["D"] if D is None else D
    mode = mode or ("realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None))
    if mode is None:
        return []
    if price is None:
        price = lambda D_, K, s, m: memo_price(D_, K, s, m, fallback=fallback)
    base = arena.EXP if D["dte0"] else arena.NORM
    out = []; free = base["t0"]; cache = {}
    for s in sorted(sigs, key=lambda x: x[0]):
        i, side, tag = int(s[0]), s[1], s[2]
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        P = dict(base, **{k: v for k, v in ex.items() if k in KEYS})
        P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
        if i < free or i < base["t0"] or i > base["t1"] or side not in ("CE", "PE"):
            continue
        K, got, why = contract(ctx, D, i, side, P, mode, price, cache)
        if got is None:
            if log is not None:
                log.append(dict(day=ctx["day"], i=i, side=side, K=K, tag=tag, why=why))
            continue
        Dm, how = got
        t = FL.exit_ladder(Dm, i, side, 0, P, _ext_of(ex))
        if t is None:
            if log is not None:
                log.append(dict(day=ctx["day"], i=i, side=side, K=K, tag=tag, why="no_fill"))
            continue
        t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60)
        out.append(t)
        free = t["i_out"] + int(P.get("cool", 60))
    return out


# ── (a) the champion-priority account ─────────────────────────────────────────────────────────────────────────────
def pool_priority(ctx, champ, idea_sigs, mode=None, price=None):
    """champ: the champion's trades this day (it is never blocked, so they are its own trades). The idea may buy at
    signal i only when the account is flat at i+1 (after the last exit, before the champion's next fill) and is sold
    at the bid of the second the champion's next trade fills (why = PREEMPT). Returns the idea's trades only."""
    D = ctx["D"]
    mode = mode or ("realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None))
    if mode is None:
        return []
    if price is None:
        price = lambda D_, K, s, m: memo_price(D_, K, s, m)
    base = arena.EXP if D["dte0"] else arena.NORM
    if champ is not None and len(champ):
        o_ = np.argsort(champ.i_in.to_numpy())
        ins = champ.i_in.to_numpy()[o_].astype(int); outs = champ.i_out.to_numpy()[o_].astype(int)
    else:
        ins = outs = np.array([], int)
    C = ins
    out = []; free = base["t0"]; last_exit = -1; cache = {}
    for s in sorted(idea_sigs, key=lambda x: x[0]):
        i, side, tag = int(s[0]), s[1], s[2]
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        P = dict(base, **{k: v for k, v in ex.items() if k in KEYS})
        P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
        if i < free or i < base["t0"] or i > base["t1"] or side not in ("CE", "PE"):
            continue
        a = i + 1
        if a <= last_exit:
            continue
        if len(C):
            busy = (ins <= a) & (a <= outs)                     # a champion position is open (or fills) at a
            if busy.any():
                continue
        K, got, why = contract(ctx, D, i, side, P, mode, price, cache)
        if got is None:
            continue
        Dm, how = got
        t = FL.exit_ladder(Dm, i, side, 0, P, _ext_of(ex))
        if t is None:
            continue
        nxt = ins[ins > a] if len(C) else np.array([])
        if len(nxt) and nxt[0] <= t["i_out"]:
            s_out = int(nxt[0])                                  # sold at the bid of the champion's fill second
            c = 0 if side == "CE" else 1
            bid = FL._ffill0(Dm["opt"][t["i_in"]:s_out + 1, 0, c, 0].astype(float))
            xb = float(bid[-1]) if np.isfinite(bid[-1]) else t["e"]
            t.update(i_out=s_out, x=xb, ret=100.0 * (xb / t["e"] - 1.0), why="PREEMPT", hold_s=s_out - t["i_in"])
        t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60)
        out.append(t)
        last_exit = t["i_out"]
        free = t["i_out"] + int(P.get("cool", 60))
    return out


def priority_both(champ_all, idea_pr):
    """the account under champion priority: the champion's own trades plus the idea's preemptible ones."""
    return pd.concat([champ_all, idea_pr], ignore_index=True) if len(idea_pr) else champ_all


# ── (c, d) coordinates ────────────────────────────────────────────────────────────────────────────────────────────
_BC = {}


def basis_table():
    """per session: the whole-day median basis arena uses (lab1s.meta) and the causal first-5-minute median."""
    if "T" in _BC:
        return _BC["T"]
    import lab1
    fut = lab1._tab("fut"); spot = lab1._tab("spot")
    f = fut[["day", "ts", "c"]].drop_duplicates(["day", "ts"]); s = spot[["day", "ts", "c"]].drop_duplicates(["day", "ts"])
    x = f.merge(s, on=["day", "ts"], suffixes=("_f", "_s"))
    x["hm"] = x.ts.str[11:16]
    x["b"] = x.c_f - x.c_s
    first5 = x[x.hm < "09:20"].groupby("day").b.median()
    whole = x.groupby("day").b.median()
    m = lab1s.meta()
    T = pd.DataFrame(dict(b_whole=whole, b_first5=first5))
    T["b_meta"] = [m[d]["basis"] if d in m else np.nan for d in T.index]
    T.index.name = "day"
    _BC["T"] = T
    return T


def basis_causal(day):
    T = basis_table()
    return float(T.b_first5.get(day, np.nan))


def meta_spot(day):
    """ctx['meta'] with pc / ph / pl / gap in the forward's (spot) coordinates: each session net of its OWN basis."""
    M = lab1s.meta(); ks = sorted(M)
    m = M[day]; j = ks.index(day)
    P = M[ks[j - 1]] if j else None
    out = dict(em=m.get("em"), rv20=m.get("rv20"), open=float(m["o"][0] - m["basis"]))
    if P is not None:
        out.update(pc=float(P["c"][-1] - P["basis"]), ph=float(np.max(P["h"]) - P["basis"]), pl=float(np.min(P["l"]) - P["basis"]))
        out["gap"] = out["open"] - out["pc"]
    return out
