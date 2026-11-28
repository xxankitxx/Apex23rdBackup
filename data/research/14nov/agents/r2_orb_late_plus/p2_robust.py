"""Robustness pass for chosen variants on one split: +30 / +120 s entry delays, a coin-side null at the same signal
seconds (20 seeds) and a random-time null with the same trades a day and the same exits (20 seeds).
    py -3.13 p2_robust.py <split> <tag> gen1.py [gen2.py ...] [--plain name=gen.py ...]
Generators after --plain are scored without the extras (references). Every variant recorded."""
import os, sys, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
t0 = time.time()
import eng, arena
import pandas as pd

split, tag = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
plain = []
if "--plain" in args:
    k = args.index("--plain"); plain = args[k + 1:]; args = args[:k]
HERE = eng.HERE
log = open(os.path.join(HERE, f"p2_{split}_{tag}.log"), "w", encoding="utf-8")
print("import", round(time.time() - t0), file=log, flush=True)
DT = ("normal", "expiry")
V, delays, nulls = {}, [], []
for p in args:
    n = os.path.basename(p).replace(".py", "").replace("gen_", "")
    V[n] = (arena.load_gen(p if os.path.isabs(p) else os.path.join(HERE, p)), DT)
    delays += [(n, 30), (n, 120)]
    nulls += [(n, "rside", 20), (n, "rtime", 20)]
for q in plain:
    n, p = q.split("=", 1)
    V[n] = (arena.load_gen(p), DT)
T = eng.run_pass(split, V, nulls=nulls, delays=delays, log=log)
pickle.dump(T, open(os.path.join(HERE, f"p2_{split}_{tag}_trades.pkl"), "wb"))
allR, allN = [], []
for name, df in T.items():
    if "~" in name:
        allN.append(eng.null_rows(name, df, split, DT))
        continue
    R = eng.rows(name, df, split, DT)
    note = f"{split} robustness pass {tag}" + (" (delay of a finalist, not a selection)" if "+d" in name else "")
    arena.record(eng.THEME, f"{name}@{split}", R, note)
    allR.append(R)
R = pd.concat(allR, ignore_index=True)
R.to_csv(os.path.join(HERE, f"p2_{split}_{tag}.csv"), index=False)
eng.show(R, log)
if allN:
    Nn = pd.concat(allN, ignore_index=True)
    Nn.to_csv(os.path.join(HERE, f"p2_{split}_{tag}_null.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(Nn.to_string(index=False), file=log, flush=True)
print("done", round(time.time() - t0), file=log, flush=True)
