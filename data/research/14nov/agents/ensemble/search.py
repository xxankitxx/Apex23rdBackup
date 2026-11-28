"""ensemble step 3: standalone table, sanity replica of the champion, the prior (untuned) ensemble, and the greedy
scheduler search - all on the FOUND bank only."""
import os, sys, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import sched as S

B = pd.read_parquet(os.path.join(HERE, "bank_found.parquet"))
days = arena.sessions("found")
DT = {}
for typ in ("normal", "expiry"):
    DT[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
               and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
bank = S.Bank(B, DT)
print({k: len(v) for k, v in DT.items()}, "bank rows", len(B))

# 1. every family alone (one unit, all day), every exit
rows = []
for typ in ("normal", "expiry"):
    for f in bank.fams:
        for x in bank.exits:
            sc = bank.score([(f, x, "all")], typ)
            rows.append(dict(typ=typ, fam=f, exit=x, **sc))
A = pd.DataFrame(rows)
A.to_csv(os.path.join(HERE, "alone_found.csv"), index=False)
pd.set_option("display.width", 250)
for typ in ("normal", "expiry"):
    a = A[A.typ == typ].pivot(index="fam", columns="exit", values="day_sum")
    a["trades_def"] = A[(A.typ == typ) & (A.exit == "def")].set_index("fam").trades
    a["h1_def"] = A[(A.typ == typ) & (A.exit == "def")].set_index("fam").h1
    a["h2_def"] = A[(A.typ == typ) & (A.exit == "def")].set_index("fam").h2
    print(f"\n== {typ}: day_sum alone on found by exit\n", a.round(1).to_string())

# 2. champion replica (must match arena's champion trades on found)
C = arena.champion_trades()
for typ, u in (("normal", [("pb", "def", "all")]), ("expiry", [("x10", "def", "all")])):
    sc = bank.score(u, typ)
    cs = arena.stats(C[C.day.isin(DT[typ])], DT[typ])
    print(f"champion replica {typ}: bank {sc}  harness day_sum {cs.get('day_sum')} trades {cs.get('trades')} t {cs.get('t')}")

# 3. the prior ensemble (no tuning: the four-year fades first, then the champion; expiry momentum + range fade)
PRIOR = {"normal": [("orbf15", "def", "all"), ("fade20_6", "def", "all"), ("fade60_7", "def", "all"), ("pb", "def", "all")],
         "expiry": [("mom10_3", "w", "all"), ("orbf15", "def", "all")]}
for typ in ("normal", "expiry"):
    print("PRIOR", typ, bank.score(PRIOR[typ], typ))

# 4. greedy search
log = []; tried = 0; specs = {}
for name, wins, gates in (("G1", ("all", "am", "pm"), (None,)), ("G2", ("all", "am", "pm", "open", "mid", "late"), (None, "trend", "chop", "quiet", "wide"))):
    spec = {}
    for typ in ("normal", "expiry"):
        cands = [tuple(x for x in (f, xx, w, g) if x is not None) for f, xx, w, g in itertools.product(bank.fams, bank.exits, wins, gates)]
        print(f"\n{name} {typ}: {len(cands)} candidate units", flush=True)
        units, sc, n = S.greedy(bank, typ, cands, margin=5.0, max_units=8, log=log)
        tried += n
        spec[typ] = units
        print(f"{name} {typ} final: {sc}")
    specs[name] = spec
json.dump(dict(PRIOR=PRIOR, **specs), open(os.path.join(HERE, "specs.json"), "w"), indent=1)
pd.DataFrame(log).to_csv(os.path.join(HERE, "greedy_log.csv"), index=False)
print("candidate evaluations in the greedy search:", tried)
