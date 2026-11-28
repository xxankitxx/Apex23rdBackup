"""robustness of the leading found result (xfade entries + mean exits), FOUND split only:
  * entry delayed 30 s and 60 s (does the edge live in the break second's microstructure?)
  * model pricing (constant IV) instead of real-IV (is it an artifact of the minute-IV interpolation?)
  * the mean-exit minimum hold raised to 180 s.
arena.run_day prices everything. Writes check_found.parquet."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import ladders as LD, genlib
import arena, r2fx
from ladders import R45

_orig = arena._price; _MEMO = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig(D, K, side, mode)
    return _MEMO[k]


arena._price = _price
LAD = {"R45mr06": LD.NV["R45mr06"], "R45mr12": LD.NV["R45mr12"], "CH": LD.NV["CH"],
       "R45mr06m180": LD.ST(("mr", 600, 180), **R45)}


def main(split="found"):
    t0 = time.time(); out = []
    for n, d in enumerate(arena.sessions(split)):
        if arena.is_expiry(d):
            continue
        c = arena.context(d)
        if c is None:
            continue
        _MEMO.clear(); r2fx.prep(c)
        sig = genlib.one_stream(c, "xf")
        for vn, lad in LAD.items():
            for delay in (0, 30, 60):
                if vn == "R45mr06m180" and delay:
                    continue
                s2 = [(i + delay, s, t, e) for (i, s, t, e) in LD.apply(c, sig, lad)]
                for t in arena.run_day(c, s2):
                    t.update(var=vn, delay=delay, mode="realiv"); out.append(t)
            if vn != "R45mr06m180":
                for t in arena.run_day(c, LD.apply(c, sig, lad), mode="model"):
                    t.update(var=vn, delay=0, mode="model"); out.append(t)
        if n % 10 == 0:
            print(n, d, round(time.time() - t0, 1), len(out), flush=True)
    T = pd.DataFrame(out)
    T.to_parquet(os.path.join(HERE, f"check_{split}.parquet"))
    print("done", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
