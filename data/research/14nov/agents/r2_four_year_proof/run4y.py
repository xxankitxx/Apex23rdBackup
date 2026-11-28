"""run4y: (1) the calibration on the found split, (2) the pre-holdout four-year port. One process, single-threaded.

Arms (one trade table, column 'arm'):
  A  the arena itself: real per-second forward, the arena's pricing (real IV where the minute history exists)
  B  real per-second forward, the model option (what pricing alone does)
  S  real per-second forward, signals snapped to the minute's close, the model option (what the snap does)
  C  the 1-minute port: synthetic per-second path from the bars, snapped signals, the model option
Found days get A, B, S, C; pre-holdout days get C only (that is all the four-year lab can do).
Time-of-day buckets: arm A and C on found, C on pre-holdout."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import port, arena, lab1s

OUT = port.HERE


def tag(T, **kw):
    for t in T:
        t.update(kw)
    return T


def main(which):
    G = port.gens()
    rows = []; brows = []
    t0 = time.time()
    if "found" in which:
        days = port.found_days()
        for n, d in enumerate(days):
            real = arena.context(d)
            syn = port.ctx_1m(d)
            for k, (g, _) in G.items():
                if real is not None:
                    s = g(real) or []
                    rows += tag(arena.run_day(real, s), variant=k, arm="A", split="found")
                    rows += tag(arena.run_day(real, s, mode="model"), variant=k, arm="B", split="found")
                    rows += tag(arena.run_day(real, port.snap(s), mode="model"), variant=k, arm="S", split="found")
                if syn is not None:
                    rows += tag(arena.run_day(syn, port.snap(g(syn)), mode="model"), variant=k, arm="C", split="found")
            for arm, cx in (("A", real), ("C", syn)):
                if cx is None:
                    continue
                for (tr, mode, bn), s in port.bucket_sigs(cx).items():
                    T = arena.run_day(cx, s if arm == "A" else port.snap(s), mode=None if arm == "A" else "model")
                    brows += tag(T, variant=f"{tr}|{mode}", bucket=bn, arm=arm, split="found")
            if n % 10 == 0:
                print("found", n, d, round(time.time() - t0), "s", flush=True)
        pd.DataFrame(rows).to_parquet(os.path.join(OUT, "trades_found.parquet"))
        pd.DataFrame(brows).to_parquet(os.path.join(OUT, "buckets_found.parquet"))
        rows = []; brows = []
    if "pre" in which:
        days = port.pre_days()
        for n, d in enumerate(days):
            syn = port.ctx_1m(d)
            if syn is None:
                continue
            for k, (g, _) in G.items():
                rows += tag(arena.run_day(syn, port.snap(g(syn)), mode="model"), variant=k, arm="C", split="pre")
            for (tr, mode, bn), s in port.bucket_sigs(syn).items():
                brows += tag(arena.run_day(syn, port.snap(s), mode="model"), variant=f"{tr}|{mode}", bucket=bn, arm="C", split="pre")
            if n % 25 == 0:
                print("pre", n, d, round(time.time() - t0), "s", flush=True)
        pd.DataFrame(rows).to_parquet(os.path.join(OUT, "trades_pre.parquet"))
        pd.DataFrame(brows).to_parquet(os.path.join(OUT, "buckets_pre.parquet"))
    print("done", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["found", "pre"])
