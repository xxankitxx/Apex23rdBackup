"""r2_fade_exits grid: every entry stream x every exit ladder, plus random entries x every ladder, on ONE split
(found for tuning). Priced by arena.run_day (the harness's own P&L code), pricing memoised per (day, strike, side).
Streams run one position at a time (as the account); random entries run one signal per call (no blocking), so their
per-trade mean is the ladder's value on entries with no edge. Writes grid_<split>.parquet."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import ladders as LD
import arena, r2fx

_orig = arena._price; _MEMO = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig(D, K, side, mode)
    return _MEMO[k]


arena._price = _price


def main(split="found", limit=None, nrand=6):
    t0 = time.time(); out = []
    days = arena.sessions(split)
    if limit:
        days = days[:limit]
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        _MEMO.clear()
        r2fx.prep(c)
        V = LD.EV if typ == "expiry" else LD.NV
        S = LD.streams(c)
        rnd = LD.random_entries(c, nrand)
        for vn, lad in V.items():
            for sn, sig in S.items():
                if vn == "OWN" and sn not in ("xf",):
                    continue
                for t in arena.run_day(c, LD.apply(c, sig, lad)):
                    t["stream"] = sn; t["var"] = vn; t["typ"] = typ; out.append(t)
            if vn == "OWN":
                continue
            for k, s in enumerate(rnd):
                for t in arena.run_day(c, LD.apply(c, [s], lad)):
                    t["stream"] = "rnd"; t["var"] = vn; t["typ"] = typ; t["rk"] = k; out.append(t)
        if n % 5 == 0:
            print(n, d, typ, round(time.time() - t0, 1), len(out), {k: len(v) for k, v in S.items()}, flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(os.path.join(HERE, f"grid_{split}{'_test' if limit else ''}.parquet"))
    print("done", round(time.time() - t0, 1), len(T), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found", int(sys.argv[2]) if len(sys.argv) > 2 else None)
