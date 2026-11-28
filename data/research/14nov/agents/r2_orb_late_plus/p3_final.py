"""Pass 3: the three finalists (fixed after found tuning), each ONCE on judged and window, both day types, with
+30 / +120 s delays and the two nulls; references: the original gen_orb_late.py (re-score on real-IV), the auditor's
untuned 15-minute orbfade (champion ladders) and orbfade with the 45-minute expiry clock. Every variant recorded."""
import os, sys, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
t0 = time.time()
import eng, arena
import gens as AG
import pandas as pd

HERE = eng.HERE
log = open(os.path.join(HERE, "p3_final.log"), "w", encoding="utf-8")
print("import", round(time.time() - t0), file=log, flush=True)
DT, N, E = ("normal", "expiry"), ("normal",), ("expiry",)
FIN = ["orbl_rev45", "orb4_rev45", "orb6_rev45"]
V = {n: (arena.load_gen(os.path.join(HERE, f"gen_{n}.py")), DT) for n in FIN}
V["orig"] = (arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"), N)
V["ORBF"] = (AG.orbfade, DT)
V["xORBF_e45"] = (lambda ctx: [(i, s, t, dict(hold=2700)) for (i, s, t) in AG.orbfade(ctx)] if ctx["D"]["dte0"] else [], E)
delays = [(b, s) for b in FIN for s in (30, 120)]
nulls = [(b, k, 20) for b in FIN for k in ("rside", "rtime")]
allR, allN = [], []
for split in ("judged", "window"):
    T = eng.run_pass(split, V, nulls=nulls, delays=delays, log=log)
    pickle.dump(T, open(os.path.join(HERE, f"p3_{split}_trades.pkl"), "wb"))
    for name, df in T.items():
        base = name.split("~")[0].split("+")[0]
        dts = V[base][1]
        if "~" in name:
            allN.append(eng.null_rows(name, df, split, dts))
            continue
        R = eng.rows(name, df, split, dts)
        note = ("FINALIST, evaluated once" if name in FIN else ("delay check of a finalist" if "+d" in name else "reference re-score"))
        arena.record(eng.THEME, f"{name}@{split}", R, note)
        allR.append(R)
    print(split, "done", round(time.time() - t0), file=log, flush=True)
R = pd.concat(allR, ignore_index=True)
R.to_csv(os.path.join(HERE, "p3_final.csv"), index=False)
eng.show(R, log)
Nn = pd.concat(allN, ignore_index=True)
Nn.to_csv(os.path.join(HERE, "p3_final_null.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(Nn.to_string(index=False), file=log, flush=True)
print("done", round(time.time() - t0), file=log, flush=True)
