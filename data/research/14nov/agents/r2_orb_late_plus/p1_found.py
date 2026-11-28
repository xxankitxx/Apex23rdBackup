"""Pass 1, FOUND split only: the grid of entries x exits, normal and expiry days, in one pass. Every variant recorded."""
import os, sys, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
t0 = time.time()
import eng, olp, arena
import gens as AG
import pandas as pd

HERE = eng.HERE
log = open(os.path.join(HERE, "p1_found.log"), "w", encoding="utf-8")
print("import", round(time.time() - t0), file=log, flush=True)
N, E = ("normal",), ("expiry",)
V = {}
V["orig"] = (arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"), N)
U15 = {15: 150}
ENT = {
    "A": dict(ranges=(30, 60)),
    "B": dict(ranges=(30, 45, 60, 90)),
    "C": dict(ranges=(), xold=40),
    "D": dict(ranges=(30, 45, 60, 90), second="any"),
    "D2": dict(ranges=(30, 45, 60, 90), second="other"),
    "E": dict(ranges=(30, 45, 60, 90), xold=40),
    "F": dict(ranges=(30, 60), second="any"),
    "H": dict(ranges=(15,), mmin={15: 15}, until=U15),
    "HB": dict(ranges=(15, 30, 45, 60, 90), mmin={15: 15, 30: 60, 45: 60, 60: 60, 90: 60}, until=U15),
}
for en, kw in ENT.items():
    for kn in ("champ", "rev45", "rev60", "tp20"):
        V[f"{en}_{kn}"] = (olp.make(kn=kn, ke=None, **kw), N)
for age in (30, 60):
    for kn in ("champ", "rev45"):
        V[f"C{age}_{kn}"] = (olp.make(ranges=(), xold=age, kn=kn), N)
for mm in (45, 75):
    V[f"B_m{mm}_rev45"] = (olp.make(ranges=(30, 45, 60, 90), mmin=mm, kn="rev45"), N)
# expiry days
for en in ("A", "B"):
    for ke in ("champ", "e45", "erev45"):
        V[f"x{en}_{ke}"] = (olp.make(kn=False, ke=ke, **ENT[en]), E)
V["xC_e45"] = (olp.make(kn=False, ke="e45", ranges=(), exold=40), E)
V["xD_e45"] = (olp.make(kn=False, ke="e45", **ENT["D"]), E)
for ke in ("champ", "e45"):
    V[f"xH_{ke}"] = (olp.make(kn=False, ke=ke, **ENT["H"]), E)


def orbfade_e(hold):
    def f(ctx):
        if not ctx["D"]["dte0"]:
            return []
        return [(i, s, t, dict(hold=hold)) if hold else (i, s, t) for (i, s, t) in AG.orbfade(ctx)]
    return f


V["xORBF_champ"] = (orbfade_e(None), E)
V["xORBF_e45"] = (orbfade_e(2700), E)
V["ORBF_champ"] = (lambda ctx: [] if ctx["D"]["dte0"] else AG.orbfade(ctx), N)
print(len(V), "variants", file=log, flush=True)

T = eng.run_pass("found", V, log=log)
pickle.dump(T, open(os.path.join(HERE, "p1_found_trades.pkl"), "wb"))
allR = []
for name, (fn, dts) in V.items():
    R = eng.rows(name, T[name], "found", dts)
    arena.record(eng.THEME, name, R, "pass 1 found grid")
    allR.append(R)
R = pd.concat(allR, ignore_index=True)
R.to_csv(os.path.join(HERE, "p1_found.csv"), index=False)
eng.show(R, log)
print("done", round(time.time() - t0), file=log, flush=True)
