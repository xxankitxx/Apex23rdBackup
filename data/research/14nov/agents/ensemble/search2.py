"""ensemble step 3b (found bank only): G3 = the greedy search restricted to this agent's OWN simple families (no
snapshot of another agent's finalist), and a few hand-pruned schedules (the first units of G1 and physics-motivated
day-type splits: mean reversion on normal days, gamma momentum on expiry days)."""
import os, sys, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import sched as S

B = pd.read_parquet(os.path.join(HERE, "bank_found.parquet"))
days = arena.sessions("found")
DT = {typ: [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))] for typ in ("normal", "expiry")}
bank = S.Bank(B, DT)
specs = json.load(open(os.path.join(HERE, "specs.json")))
tried = 0

OWN = [f for f in bank.fams if f not in ("mrU", "qxf", "vband")]
spec = {}
for typ in ("normal", "expiry"):
    cands = list(itertools.product(OWN, bank.exits, ("all", "am", "pm")))
    print(f"\nG3 {typ}: {len(cands)} candidate units", flush=True)
    units, sc, n = S.greedy(bank, typ, cands, margin=5.0, max_units=8)
    tried += n; spec[typ] = units
    print(f"G3 {typ} final: {sc}")
specs["G3"] = spec

HAND = {
    "N_core4": [("mrU", "h30", "all"), ("mom20_4", "w", "all"), ("qxf", "def", "all"), ("vband", "h30", "am")],
    "N_mr3": [("mrU", "h30", "all"), ("qxf", "def", "all"), ("vband", "h30", "am")],
    "N_g1": [tuple(u) for u in specs["G1"]["normal"]],
    "N_g2": [tuple(u) for u in specs["G2"]["normal"]],
    "N_g3": spec["normal"],
    "E_m10w": [("mom10_3", "w", "all")],
    "E_m5w60": [("mom5_2", "w60", "all")],
    "E_m10w_m5w60": [("mom10_3", "w", "all"), ("mom5_2", "w60", "all")],
    "E_m5w60_m10w": [("mom5_2", "w60", "all"), ("mom10_3", "w", "all")],
    "E_m10w_m20w": [("mom10_3", "w", "all"), ("mom20_4", "w", "all")],
    "E_g3": spec["expiry"],
}
for k, u in HAND.items():
    typ = "normal" if k.startswith("N_") else "expiry"
    tried += 1
    print(k, bank.score(u, typ))
specs["CORE"] = {"normal": HAND["N_core4"], "expiry": HAND["E_m10w"]}
json.dump(specs, open(os.path.join(HERE, "specs.json"), "w"), indent=1)

# robustness of the core: drop-one and leave-one-month-out day sums
for typ, u in (("normal", HAND["N_core4"]), ("normal", HAND["N_g1"]), ("expiry", HAND["E_m10w"])):
    s, tk = bank.run(u, typ)
    m = s.groupby(s.index.str[:7]).sum().round(1)
    print(typ, len(u), "units; by month:", m.to_dict())
    for k in range(len(u)):
        print("   drop", u[k], bank.score(u[:k] + u[k + 1:], typ)["day_sum"])
print("evaluations here:", tried)
