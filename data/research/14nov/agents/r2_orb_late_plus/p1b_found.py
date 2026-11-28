"""Pass 1b, FOUND split only: plateau checks of the exit target, more ranges, per-trigger exits for the old-extreme
trigger, plus +30 / +120 s delays and the two nulls for the leading variants. Every variant recorded."""
import os, sys, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
t0 = time.time()
import eng, olp, arena
import pandas as pd

HERE = eng.HERE
log = open(os.path.join(HERE, "p1b_found.log"), "w", encoding="utf-8")
print("import", round(time.time() - t0), file=log, flush=True)
N, E = ("normal",), ("expiry",)
B4 = (30, 45, 60, 90)
B6 = (30, 45, 60, 75, 90, 120)
V = {}
V["A_rev45"] = (olp.make(ranges=(30, 60), kn="rev45"), N)
V["B_rev45"] = (olp.make(ranges=B4, kn="rev45"), N)
V["B_tp20"] = (olp.make(ranges=B4, kn="tp20"), N)
for r in (40, 80, 100):
    V[f"B_rev45_r{r}"] = (olp.make(ranges=B4, kn=f"rev45_r{r}"), N)
for tp in (15, 25):
    V[f"B_tp{tp}"] = (olp.make(ranges=B4, kn=f"tp{tp}"), N)
V["B6_rev45"] = (olp.make(ranges=B6, kn="rev45"), N)
V["B6_tp20"] = (olp.make(ranges=B6, kn="tp20"), N)
V["Emix40"] = (olp.make(ranges=B4, xold=40, kn={"orb": "rev45", "xo": "champ"}), N)
V["Emix40t"] = (olp.make(ranges=B4, xold=40, kn={"orb": "tp20", "xo": "champ"}), N)
V["Emix60"] = (olp.make(ranges=B4, xold=60, kn={"orb": "rev45", "xo": "champ"}), N)
V["E60_rev45"] = (olp.make(ranges=B4, xold=60, kn="rev45"), N)
V["C40_champ_k315"] = (olp.make(ranges=(), xold=40, kn="champ", k1=315), N)
V["C40_champ_k255"] = (olp.make(ranges=(), xold=40, kn="champ", k1=255), N)
V["xB_e45"] = (olp.make(kn=False, ke="e45", ranges=B4), E)
V["xA_e45"] = (olp.make(kn=False, ke="e45", ranges=(30, 60)), E)
delays = [(b, s) for b in ("A_rev45", "B_rev45", "B_tp20", "Emix40", "xB_e45") for s in (30, 120)]
nulls = [(b, k, 20) for b in ("A_rev45", "B_rev45", "B_tp20", "Emix40", "xB_e45") for k in ("rside", "rtime")]
print(len(V), "variants", file=log, flush=True)
T = eng.run_pass("found", V, nulls=nulls, delays=delays, log=log)
pickle.dump(T, open(os.path.join(HERE, "p1b_found_trades.pkl"), "wb"))
allR, allN = [], []
for name, df in T.items():
    base = name.split("~")[0].split("+")[0]
    dts = V[base][1]
    if "~" in name:
        allN.append(eng.null_rows(name, df, "found", dts))
        continue
    R = eng.rows(name, df, "found", dts)
    arena.record(eng.THEME, name, R, "pass 1b found" + (" (delay check)" if "+d" in name else ""))
    allR.append(R)
R = pd.concat(allR, ignore_index=True)
R.to_csv(os.path.join(HERE, "p1b_found.csv"), index=False)
eng.show(R, log)
Nn = pd.concat(allN, ignore_index=True)
Nn.to_csv(os.path.join(HERE, "p1b_found_null.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(Nn.to_string(index=False), file=log, flush=True)
print("done", round(time.time() - t0), file=log, flush=True)
