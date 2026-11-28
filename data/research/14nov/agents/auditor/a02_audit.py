"""auditor a02: one pass over every found / judged / window session; every generator in gens.GENS priced
  real   = arena.run_day as is (real-IV where the day has minute bars, the model on other normal days)
  model  = arena.run_day(mode="model") on the same days
  fill   = real-IV, but a contract with no minute bars is priced on the model instead of the signal being dropped
plus, per idea, an exact one-account merge with the champion (merged signal stream, champion first on a tie, no pause
between books, each book's own 60-s cooldown) to check arena.pool(); plus the real-IV delta of each champion entry.
Writes trades_all.parquet, merge_all.parquet, delta_check.parquet in this folder."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, gens

HERE = os.path.dirname(os.path.abspath(__file__))
N = FL.N
_RAW_RIV = arena.realiv_series
_MEMO = {}


def _riv_memo(D, K, side):
    """the same real-IV series, computed once per (day, strike, side) in this process (speed only)."""
    k = (D["day"], float(K), side)
    if k not in _MEMO:
        if _MEMO and next(iter(_MEMO))[0] != D["day"]:
            _MEMO.clear()
        _MEMO[k] = _RAW_RIV(D, K, side)
    return _MEMO[k]


arena.realiv_series = _riv_memo


def run_day_fill(ctx, sigs):
    """arena.run_day with one change: a missing real-IV contract falls back to the model (marked 'fill')."""
    D = ctx["D"]
    if not arena.has_wx(ctx["day"]):
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    out = []; free = base["t0"]; cache = {}
    for s in sorted(sigs, key=lambda x: x[0]):
        i, side, tag = int(s[0]), s[1], s[2]
        P = dict(base); P["dt"] = max(float(P["dt"]), 0.52)
        if i < free or i < base["t0"] or i > base["t1"]:
            continue
        K = arena.pick_strike(D, i, side, P["dt"])
        if K is None:
            continue
        key = (K, side)
        if key not in cache:
            px = arena.realiv_series(D, K, side); how = "realiv"
            if px is None:
                px = arena.model_series(D, K, side); how = "fill"
            o = np.full((N, 1, 2, 2), np.nan, np.float32)
            c = 0 if side == "CE" else 1
            o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
            Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
            cache[key] = (Dm, how)
        Dm, how = cache[key]
        t = FL.exit_ladder(Dm, i, side, 0, P, None)
        if t is None:
            continue
        t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60)
        out.append(t)
        free = t["i_out"] + int(P.get("cool", 60))
    return out


def merge_exact(ctx, csig, isig):
    """one account, two books: merged stream, champion first on a tie, entry only when flat (i_in > last i_out),
    and each book waits its own 60 s after its own exit."""
    ev = sorted([(s[0], 0, s) for s in csig] + [(s[0], 1, s) for s in isig], key=lambda x: (x[0], x[1]))
    out = []; last_out = -1; own = {0: 0, 1: 0}
    for i, b, s in ev:
        if i + 1 <= last_out or i < own[b]:
            continue
        t = arena.run_day(ctx, [s])
        if not t:
            continue
        t = t[0]; t["book"] = b
        out.append(t); last_out = t["i_out"]; own[b] = t["i_out"] + 60
    return out


def main():
    days = [d for sp in ("found", "judged", "window") for d in arena.sessions(sp)]
    if os.environ.get("AUD_LIMIT"):
        days = days[::len(days) // int(os.environ["AUD_LIMIT"])][:int(os.environ["AUD_LIMIT"])]
    rows, merges, dchk = [], [], []
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        D = ctx["D"]
        sigs = {g: (f(ctx) or []) for g, f in gens.GENS.items()}
        for g, sig in sigs.items():
            for mode, tr in (("real", arena.run_day(ctx, sig)), ("model", arena.run_day(ctx, sig, mode="model")),
                             ("fill", run_day_fill(ctx, sig))):
                for t in tr:
                    t.update(gen=g, mode=mode, typ=typ)
                    rows.append(t)
            rows.append(dict(gen=g, mode="nsig", day=d, typ=typ, ret=np.nan, i_in=len(sig)))
        for g in ("fade20", "fade60", "orbfade", "rand4"):
            for t in merge_exact(ctx, sigs["champion"], sigs[g]):
                t.update(gen=g, typ=typ); merges.append(t)
        # the real-IV delta of each champion entry (the harness picks the strike on the model IV)
        for t in arena.run_day(ctx, sigs["champion"]):
            if t["price"] != "realiv":
                continue
            px = arena.realiv_series(D, t["K"], t["side"])
            a = t["i_in"]; F = FL._ffill0(D["fwd"])[a]; call = t["side"] == "CE"
            iv = float(FL.iv_of(F, float(t["K"]), D["T"][a], px[a], call))
            dl_r = float(FL.greeks(F, float(t["K"]), D["T"][a], iv, call)[0]) if iv == iv else np.nan
            dl_m = float(FL.greeks(F, float(t["K"]), D["T"][a], D["iv"], call)[0])
            dchk.append(dict(day=d, typ=typ, side=t["side"], K=t["K"], F=F, iv_real=iv, iv_model=D["iv"], d_real=dl_r, d_model=dl_m))
        if n % 20 == 0:
            print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_parquet(os.path.join(HERE, "trades_all.parquet"))
    pd.DataFrame(merges).to_parquet(os.path.join(HERE, "merge_all.parquet"))
    pd.DataFrame(dchk).to_parquet(os.path.join(HERE, "delta_check.parquet"))
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
