"""skeptic re-run of F3 through arena.evaluate (pooled with the champion), both day types.
usage: py -3.13 s60_eval.py <cur|claim> <split> [<split> ...]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s60_common as S
snap, splits = sys.argv[1], tuple(sys.argv[2:])
cut, ok = S.freeze(snap)
import arena, pandas as pd
t0 = time.time()
print("snapshot", snap, "cutoff", time.strftime("%H:%M:%S", time.localtime(cut)), "wx days", len(ok), flush=True)
tag = f"{snap}_{'_'.join(splits)}"
R = arena.evaluate(S.GEN, name=f"F3_switch60_{snap}", splits=splits, save=os.path.join(S.V, f"s60_ev_{tag}.parquet"))
arena.report(R)
R.to_csv(os.path.join(S.V, f"s60_ev_{tag}.csv"), index=False)
T = pd.read_parquet(os.path.join(S.V, f"s60_ev_{tag}.parquet"))
for sp in splits:
    days = S.ddays(sp, "normal") + S.ddays(sp, "expiry")
    print(sp, "both day types", arena.stats(T[T.split == sp], days))
print("elapsed", round(time.time() - t0, 1), "s")
