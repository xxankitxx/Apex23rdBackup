"""a09 families: which of the 120 books are truly different strategies, and what each adds while the Leader is flat.
Read-only on the repository; writes only into this folder. Uses saved trades (common.py), no replay."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WIN = 60.0
THR = 0.70
LEADER = "ts_c20_9y"
t0 = time.time()

DAYS = C.days()
LIVE = C.live_days()
REPLAY = [d for d in DAYS if d not in LIVE]
BOOKS = C.books()
TR = {b: {d: C.book_trades(d, b) for d in DAYS} for b in BOOKS}
N = {b: sum(len(v) for v in TR[b].values()) for b in BOOKS}


def entries(b, d):
    return [(float(t["t_in"]), t["rr"]) for t in TR[b][d]]


def matched(a, b):
    """one-to-one greedy pairs: same day, same side, entries within 60 s"""
    m = 0
    for d in DAYS:
        ea, eb = entries(a, d), entries(b, d)
        if not ea or not eb:
            continue
        used = set()
        for ta, sa in ea:
            best, bj = None, None
            for j, (tb, sb) in enumerate(eb):
                if j in used or sb != sa:
                    continue
                g = abs(ta - tb)
                if g <= WIN and (best is None or g < best):
                    best, bj = g, j
            if bj is not None:
                used.add(bj); m += 1
    return m


# 1. pairwise overlap
nb = len(BOOKS)
M = np.zeros((nb, nb))
for i in range(nb):
    for j in range(i + 1, nb):
        if N[BOOKS[i]] and N[BOOKS[j]]:
            M[i, j] = M[j, i] = matched(BOOKS[i], BOOKS[j])
nn = np.array([N[b] for b in BOOKS], float)
mx = np.maximum.outer(nn, nn); mn = np.minimum.outer(nn, nn)
with np.errstate(divide="ignore", invalid="ignore"):
    OV = np.where(mx > 0, M / mx, 0.0)        # share of the larger book's trades matched (both ways >= this)
    CONT = np.where(mn > 0, M / mn, 0.0)      # share of the smaller book's trades matched
print("pairs done", round(time.time() - t0, 1), "s")

# clusters: average linkage on OV, merge while average overlap > 70 % (no chaining through one link)
cl = [[i] for i in range(nb)]
while True:
    best, bp = THR, None
    for x in range(len(cl)):
        for y in range(x + 1, len(cl)):
            v = np.mean([OV[i, j] for i in cl[x] for j in cl[y]])
            if v > best:
                best, bp = v, (x, y)
    if bp is None:
        break
    x, y = bp
    cl[x] = cl[x] + cl[y]; del cl[y]

# alone walks
ALONE, REP, LIV = {}, {}, {}
for b in BOOKS:
    ALONE[b] = C.walk_book(b)[0]
    REP[b] = C.walk_book(b, REPLAY)[0]
    LIV[b] = C.walk_book(b, LIVE)[0]
print("walks done", round(time.time() - t0, 1), "s")

clusters = []
for c in cl:
    mem = sorted([BOOKS[i] for i in c], key=lambda b: -ALONE[b]["end_rs"])
    idx = [BOOKS.index(b) for b in mem]
    within = [OV[i, j] for i in idx for j in idx if i < j]
    clusters.append({"name": mem[0], "best": mem[0], "members": mem, "size": len(mem),
                     "mean_overlap_within": float(np.mean(within)) if within else None,
                     "min_overlap_within": float(np.min(within)) if within else None})
clusters.sort(key=lambda c: -ALONE[c["best"]]["end_rs"])
leader_cluster = next(c["name"] for c in clusters if LEADER in c["members"])

# 2. daily return correlation between cluster best books (fresh 1,00,000 each day)
def fresh_daily(b):
    return [100.0 * (C.walk({d: TR[b][d]}, dlist=[d])[0]["end_rs"] / C.START - 1.0) for d in DAYS]

DR = {c["best"]: fresh_daily(c["best"]) for c in clusters}
names = [c["best"] for c in clusters]
A = np.array([DR[n] for n in names])
with np.errstate(invalid="ignore"):
    COR = np.corrcoef(A)
COR = np.nan_to_num(COR)

# 3. complement to the Leader: trades entered while ts_c20_9y has no open trade
def leader_open(d, t):
    for lt in TR[LEADER][d]:
        if float(lt["t_in"]) <= t <= float(lt["t_out"]):
            return True
    return False

COMP = {}
for b in BOOKS:
    if b == LEADER:
        continue
    flat = {d: [t for t in TR[b][d] if not leader_open(d, float(t["t_in"]))] for d in DAYS}
    n = sum(len(v) for v in flat.values())
    s_all = C.walk(flat)[0]
    s_live = C.walk({d: flat[d] for d in LIVE}, dlist=LIVE)[0]
    s_rep = C.walk({d: flat[d] for d in REPLAY}, dlist=REPLAY)[0]
    COMP[b] = {"trades": N[b], "flat_trades": n, "flat_share": n / N[b] if N[b] else 0.0,
               "flat_end_rs": s_all["end_rs"], "flat_lost": s_all["lost"], "flat_won": s_all["won"],
               "flat_live_trades": s_live["trades"], "flat_live_end_rs": s_live["end_rs"],
               "flat_replay_trades": s_rep["trades"], "flat_replay_end_rs": s_rep["end_rs"]}
print("complement done", round(time.time() - t0, 1), "s")

out = {
    "method": {"window_s": WIN, "same_side": True, "overlap": "one-to-one matched entries / trades of the larger book",
               "clustering": "average linkage, merge while mean pairwise overlap > 0.70",
               "daily_return": "each day from a fresh 1,00,000 (book alone)",
               "leader_flat": "entry time not inside any ts_c20_9y trade (t_in..t_out) the same day",
               "days": len(DAYS), "live_days": LIVE, "replay_days": len(REPLAY)},
    "leader_cluster": leader_cluster,
    "clusters": [dict(c, best_alone={k: ALONE[c["best"]][k] for k in ("end_rs", "trades", "lost", "won")},
                      best_replay_end_rs=REP[c["best"]]["end_rs"], best_live_end_rs=LIV[c["best"]]["end_rs"],
                      best_replay_trades=REP[c["best"]]["trades"], best_live_trades=LIV[c["best"]]["trades"],
                      complement=COMP.get(c["best"])) for c in clusters],
    "books": {b: {"trades": N[b], "lost": ALONE[b]["lost"], "end_rs": ALONE[b]["end_rs"],
                  "replay_end_rs": REP[b]["end_rs"], "replay_trades": REP[b]["trades"],
                  "live_end_rs": LIV[b]["end_rs"], "live_trades": LIV[b]["trades"],
                  "cluster": next(c["name"] for c in clusters if b in c["members"]),
                  "overlap_with_leader": float(OV[BOOKS.index(b), BOOKS.index(LEADER)]),
                  "contained_in_or_contains_leader": float(CONT[BOOKS.index(b), BOOKS.index(LEADER)]),
                  "complement": COMP.get(b)} for b in BOOKS},
    "corr_names": names,
    "corr": [[round(float(x), 3) for x in r] for r in COR],
    "top_pairs": sorted([{"a": BOOKS[i], "b": BOOKS[j], "overlap": round(float(OV[i, j]), 3),
                          "containment": round(float(CONT[i, j]), 3)}
                         for i in range(nb) for j in range(i + 1, nb) if OV[i, j] > 0.5],
                        key=lambda r: -r["overlap"]),
}
out["matched"] = {"names": BOOKS, "M": M.astype(int).tolist(), "n": [N[b] for b in BOOKS]}
json.dump(out, open(os.path.join(HERE, "stage1.json"), "w"), indent=1, default=float)
print("done", round(time.time() - t0, 1), "s;", len(clusters), "clusters")
