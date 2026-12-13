"""stage 2: shortlist, creation dates, correlations among the picks; writes result.json"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
o = json.load(open(os.path.join(HERE, "stage1.json")))
B = o["books"]
DAYS = C.days(); LIVE = C.live_days()
LEADER = "ts_c20_9y"

# creation dates: first commit of apex/config.py naming the book (generated _r00N books: their rule id);
# the m*_s* grid sits in config.py's first commit (23 Oct). Commit date can trail the code by a day or so.
dates = {}
for r in csv.reader(open(os.path.join(HERE, "git_dates.csv"))):
    n, d, f = (r + ["", ""])[:3]
    dates[n] = min([x for x in (d, f) if x] or ["2026-10-23"])
for b in B:
    first = dates.get(b, "2026-10-23")
    seen = [d for d in DAYS if d <= first]
    B[b]["created_git"] = first
    B[b]["days_scored_on_or_before_creation"] = len(seen)
    B[b]["in_sample_share"] = len(seen) / len(DAYS)


# families: join clusters when one book's entries sit >= 80 % inside another's (a filtered subset, e.g. a rule-restricted
# twin) and the pair still shares >= 15 % of the larger book's trades (so a 3,000-trade book does not swallow small ones)
MM = o["matched"]; BN = MM["names"]; Mx = np.array(MM["M"], float); Nn = np.array(MM["n"], float)
cl_of = {b: B[b]["cluster"] for b in B}
parent = {c["name"]: c["name"] for c in o["clusters"]}
def root(x):
    while parent[x] != x:
        x = parent[x]
    return x
links = []
for i in range(len(BN)):
    for j in range(i + 1, len(BN)):
        if not Nn[i] or not Nn[j]:
            continue
        cont, ov = Mx[i, j] / min(Nn[i], Nn[j]), Mx[i, j] / max(Nn[i], Nn[j])
        if cont >= 0.8 and ov >= 0.15 and cl_of[BN[i]] != cl_of[BN[j]]:
            links.append((BN[i], BN[j], round(cont, 3), round(ov, 3)))
            parent[root(cl_of[BN[i]])] = root(cl_of[BN[j]])
fam = {}
for c in o["clusters"]:
    fam.setdefault(root(c["name"]), []).append(c["name"])
families = []
for k, cls in fam.items():
    mem = sorted([m for c in o["clusters"] if c["name"] in cls for m in c["members"]], key=lambda b: -B[b]["end_rs"])
    families.append({"name": mem[0], "clusters": cls, "members": mem})
families.sort(key=lambda f: -B[f["name"]]["end_rs"])
for f in families:
    for m in f["members"]:
        B[m]["family"] = f["name"]
LFAM = B[LEADER]["family"]

# pick: per family the best member (by whole-run end) that has >= 10 trades and ends above 1,00,000 on both the
# replayed days and the live days, then drop picks whose entries sit >= 80 % inside the Leader's
picks, rejected = [], []
for c in families:
    ok = [m for m in c["members"] if B[m]["trades"] >= 10 and B[m]["replay_end_rs"] > C.START and B[m]["live_end_rs"] > C.START]
    if not ok:
        continue
    p = ok[0]
    if B[p]["family"] != LFAM and B[p]["contained_in_or_contains_leader"] >= 0.8:
        rejected.append({"book": p, "cluster": c["name"], "why": "%.0f %% of its entries are the Leader's (same side, 60 s)"
                         % (100 * B[p]["contained_in_or_contains_leader"])})
        continue
    picks.append({"book": p, "family": c["name"], "family_size": len(c["members"]), "cluster": B[p]["cluster"]})

# fresh-1,00,000 daily returns of the picks, and their correlation
TR = {p["book"]: {d: C.book_trades(d, p["book"]) for d in DAYS} for p in picks}
DR = {b: [100.0 * (C.walk({d: TR[b][d]}, dlist=[d])[0]["end_rs"] / C.START - 1.0) for d in DAYS] for b in TR}
names = [p["book"] for p in picks]
COR = np.nan_to_num(np.corrcoef(np.array([DR[n] for n in names])))
LIVE_IDX = [DAYS.index(d) for d in LIVE]
CORL = np.nan_to_num(np.corrcoef(np.array([[DR[n][i] for i in LIVE_IDX] for n in names])))
for p in picks:
    b = p["book"]
    p.update({k: B[b][k] for k in ("trades", "lost", "end_rs", "replay_end_rs", "replay_trades", "live_end_rs", "live_trades",
                                   "created_git", "days_scored_on_or_before_creation", "overlap_with_leader",
                                   "contained_in_or_contains_leader")})
    p["corr_with_leader_daily"] = None
    p["complement"] = B[b]["complement"]
lead_daily = [100.0 * (C.walk({d: C.book_trades(d, LEADER)}, dlist=[d])[0]["end_rs"] / C.START - 1.0) for d in DAYS]
for p in picks:
    if p["book"] != LEADER:
        p["corr_with_leader_daily"] = round(float(np.corrcoef(DR[p["book"]], lead_daily)[0, 1]), 3)

# cluster-best correlation summary: how many cluster pairs move together
cn, cm = o["corr_names"], np.array(o["corr"])
hi = [(cn[i], cn[j], float(cm[i, j])) for i in range(len(cn)) for j in range(i + 1, len(cn)) if cm[i, j] >= 0.6]

res = {
    "method": o["method"] | {"shortlist_rule": ">=10 trades, ends above 1,00,000 alone on the 26 replayed days and on the 10 live "
                                                 "days, best such member of its cluster, not >=80 % inside the Leader's entries",
                             "created": "first commit naming the book in apex/config.py (or its council file); _r00N books: their rule id"},
    "leader": LEADER, "leader_cluster": o["leader_cluster"],
    "n_clusters": len(o["clusters"]),
    "clusters": o["clusters"], "n_families": len(families), "families": families, "family_links": links,
    "cluster_best_corr": {"names": cn, "matrix": o["corr"], "pairs_at_or_above_0.6": hi},
    "shortlist": picks, "rejected_near_leader": rejected,
    "shortlist_corr_all_days": {"names": names, "matrix": [[round(float(x), 3) for x in r] for r in COR]},
    "shortlist_corr_live_days": {"names": names, "matrix": [[round(float(x), 3) for x in r] for r in CORL]},
    "books": B,
    "matched_entries": MM,
    "near_twin_pairs_over_0.5": o["top_pairs"],
}
json.dump(res, open(os.path.join(HERE, "result.json"), "w"), indent=1, default=float)
for p in picks:
    cp = p["complement"] or {}
    print(f"{p['book']:18s} fam={p['family']:16s}({p['family_size']:2d}) n={p['trades']:4d} L={p['lost']:4d} all={C.inr(p['end_rs']):>16s} "
          f"rep={C.inr(p['replay_end_rs']):>14s} live={C.inr(p['live_end_rs']):>12s} made={p['created_git']} insample={p['days_scored_on_or_before_creation']:2d} "
          f"rL={p['corr_with_leader_daily']} flat={cp.get('flat_trades')} {C.inr(cp.get('flat_end_rs', 0))} liveflat={cp.get('flat_live_trades')} {C.inr(cp.get('flat_live_end_rs', 0))}")
print("rejected", rejected)
print(len(families), "families")
for f in families:
    if len(f["clusters"]) > 1: print(" ", f["name"], f["clusters"])
print(links)
print(names)
for n, r in zip(names, COR):
    print(f"{n:18s}", " ".join(f"{x:5.2f}" for x in r))
print("cluster-best pairs >=0.6:", len(hi), hi[:15])
