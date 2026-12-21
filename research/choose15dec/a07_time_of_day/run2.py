"""a07 run 2: schedules found by SEARCH on the account simulator, on the training days only.
  mode A  : today's four only; per window the best member set and order (coordinate ascent over the windows)
  mode B  : the four + one outside book per window, the book chosen by the account's money on the training days
  mode C  : three books per window chosen one at a time by the account's money on the training days
usage: run2.py <A|B|C> <first18|all36|last18>"""
import sys, json, os, time, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sched import *
MODE, TN = sys.argv[1], sys.argv[2]
train = {"first18": K.H1, "all36": K.DAYS, "last18": K.H2}[TN]; tn = TN + ("(reverse)" if TN == "last18" else "")
t0 = time.time(); K.four_days()
rows = []
def add(name, kind, wset, edges, lists, plain=False):
    r, by, sc = card(name, kind, wset, tn, edges, lists, plain); rows.append(r); print(short(r), flush=True)
def obj(edges, lists, big=True):
    return money(run(edges, lists, days=train), train, big)

if MODE == "A":
    subsets = [list(c) for k in (4, 3, 2, 1) for c in itertools.combinations(FOUR, k)]
    for wn in ("2w@10:00", "2w@12:00", "3w", "4w", "6w"):
        edges = WINSETS[wn]; nW = len(edges) - 1
        for vn, minsize, big in (("any", 1, True), ("drop at most one", 3, True), ("any, big days left out of the search", 1, False)):
            if TN != "first18" and vn != "any":
                continue
            L = [list(FOUR) for _ in range(nW)]; best = obj(edges, L, big)
            for _pass in range(2):
                ch = False
                for w in range(nW):
                    for s in subsets:
                        if len(s) < minsize or s == L[w]: continue
                        T = L[:w] + [s] + L[w + 1:]; v = obj(edges, T, big)
                        if v > best * 1.02:          # a change must add 2 % on the training days to count
                            best, L, ch = v, T, True
                if not ch: break
            add(f"A search in/out [{vn}] {wn} built {tn}", "A four in/out, searched on the account", wn, edges, L)
            if vn == "any":
                for w in range(nW):       # then the order inside each window
                    for p in itertools.permutations(L[w]):
                        T = L[:w] + [list(p)] + L[w + 1:]; v = obj(edges, T, big)
                        if v > best * 1.02: best, L = v, T
                add(f"A search in/out+order {wn} built {tn}", "A four in/out + order, searched on the account", wn, edges, L)
                # order only, the four everywhere
                L = [list(FOUR) for _ in range(nW)]; best = obj(edges, L, big)
                for w in range(nW):
                    for p in itertools.permutations(FOUR):
                        T = L[:w] + [list(p)] + L[w + 1:]; v = obj(edges, T, big)
                        if v > best * 1.02: best, L = v, T
                add(f"A search order-only {wn} built {tn}", "A four, order only, searched on the account", wn, edges, L)
        print(wn, round(time.time() - t0), "s", flush=True)

def wcount(edges):
    g = {}
    for d in train:
        for t in K.trades(d):
            k = (t["book"], widx(edges, tod(t["_tr"]))); g[k] = g.get(k, 0) + 1
    return g

if MODE == "B":
    for wn in (("2w@12:00", "4w", "6w") if TN != "last18" else ("4w",)):
        edges = WINSETS[wn]; nW = len(edges) - 1; n = wcount(edges)
        base = obj(edges, [list(FOUR)] * nW); pick = []
        for w in range(nW):
            bestv, bestb = base, None
            for b in K.BOOKS:
                if b in V4 or n.get((b, w), 0) < 5: continue
                T = [list(FOUR) for _ in range(nW)]; T[w] = FOUR + [b]
                v = obj(edges, T)
                if v > bestv * 1.02: bestv, bestb = v, b
            pick.append(bestb); print("  ", wn, wlabels(edges)[w], bestb, round(bestv), "base", round(base), round(time.time() - t0), "s", flush=True)
        add(f"B search four+1 last {wn} built {tn}", "B four + one outside book per window (searched on the account)", wn, edges, [FOUR + ([p] if p else []) for p in pick])
        add(f"B search four+1 first {wn} built {tn}", "B the searched outside book ahead of the four", wn, edges, [([p] if p else []) + FOUR for p in pick])

if MODE == "C":
    for wn in (("2w@12:00", "4w") if TN == "first18" else ("4w",)):
        edges = WINSETS[wn]; nW = len(edges) - 1; n = wcount(edges); final = []
        for w in range(nW):
            cur = []; bestv = 0
            for k in range(3):
                bb = None
                for b in K.BOOKS:
                    if b in cur or n.get((b, w), 0) < 5: continue
                    T = [list(FOUR) for _ in range(nW)]; T[w] = cur + [b]
                    v = obj(edges, T)
                    if v > bestv: bestv, bb = v, b
                if bb is None: break
                cur.append(bb)
            final.append(cur); print("  ", wn, wlabels(edges)[w], cur, round(bestv), round(time.time() - t0), "s", flush=True)
        add(f"C search best3 {wn} built {tn}", "C best three per window (searched on the account, other windows = the four)", wn, edges, final)
json.dump(rows, open(os.path.join(HERE, f"summary_run2_{MODE}_{TN}.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0), "s")
