"""12 Dec: exit rules tried on the account's own 257 trades, second by second, judged by the owner's bar:
"Do not at all compromise with winning trades". A rule may only ADD an earlier sale; the sale fills at the bid one second
after the rule fires. For every rule: how many winning trades it touches (and what that costs), how many losing trades
it makes smaller or larger, and the same on the two halves and on replayed / live days."""
import collections, itertools, os, pickle, sys
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
T = pickle.load(open(os.path.join(OUT, "joined.pkl"), "rb")); P = pickle.load(open(os.path.join(OUT, "paths.pkl"), "rb"))
days = sorted({t["day"] for t in T}); H1 = set(days[:18])
X = []
for i, t in enumerate(T):
    p = P[i]; e = t["entry"]; n = max(1, min(p["n"], len(p["bid"]) - 2))
    g = 100.0 * (p["bid"][: n + 1].astype(float) / e - 1.0)                 # gain at the bid, each held second
    f = p["sgn"] * (p["fut"][: n + 1].astype(float) - float(p["fut"][0]))  # index points in the trade's favour
    X.append(dict(t=t, g=g, f=f, n=n, pk=np.maximum.accumulate(g), ret=t["ret"], book=t["src"], lost=t["lost"], h1=t["day"] in H1, live=t["kind"] == "live"))

def fire(x, kind, a, b=None):
    g, pk, n = x["g"], x["pk"], x["n"]
    if kind == "stop":            # bid at or under -a %
        m = g <= -a
    elif kind == "lock":          # once +a % was seen, sell at or under +b %
        m = (pk >= a) & (g <= b)
    elif kind == "never":         # a minutes in, never above +b %, and under the entry now
        s = int(a * 60)
        if s >= n: return None
        return s if (pk[s] < b and g[s] < 0) else None
    elif kind == "idx":           # index a points against the entry
        m = np.nan_to_num(x["f"], nan=0.0) <= -a
    elif kind == "giveback":      # once +a % seen, sell when b of the peak gain is given back
        m = (pk >= a) & (g <= pk * (1 - b))
    elif kind == "under":         # under -b % at any time in the first a minutes
        s = int(a * 60); m = np.zeros(len(g), bool); m[: s + 1] = g[: s + 1] <= -b
    idx = np.flatnonzero(m[:n])   # must fire before the book's own exit second
    return int(idx[0]) if len(idx) else None

def run(kind, a, b=None, books=None):
    out = collections.Counter(); chg = []
    for x in X:
        if books and x["book"] not in books: continue
        s = fire(x, kind, a, b)
        if s is None: continue
        new = float(x["g"][min(s + 1, x["n"])]); d = new - x["ret"]
        chg.append((x, new, d))
    return chg

def score(chg, sel=lambda x: True):
    c = [(x, new, d) for x, new, d in chg if sel(x)]
    w = [(x, new, d) for x, new, d in c if not x["lost"]]; l = [(x, new, d) for x, new, d in c if x["lost"]]
    return dict(w_touched=len(w), w_cost=sum(d for _, _, d in w), w_to_loss=sum(1 for x, new, d in w if new <= 0),
                l_touched=len(l), l_better=sum(1 for _, _, d in l if d > 0), l_worse=sum(1 for _, _, d in l if d < 0), l_gain=sum(d for _, _, d in l),
                l_to_win=sum(1 for x, new, d in l if new > 0), net=sum(d for _, _, d in c))

BOOKS = ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk")
GRID = [("stop", a, None) for a in (3, 4, 5, 6, 7, 8, 9, 10, 12, 14)] + \
       [("lock", a, b) for a in (3, 5, 8, 10, 12, 15, 20) for b in (-5, -3, -1, 0, 1, 3, 5) if b < a - 1] + \
       [("never", a, b) for a in (1, 2, 3, 5, 8, 12, 20) for b in (0.5, 1, 2, 3, 5)] + \
       [("idx", a, None) for a in (10, 15, 20, 25, 30, 40, 50)] + \
       [("giveback", a, b) for a in (5, 8, 10, 15, 20, 30) for b in (0.3, 0.5, 0.7, 1.0)] + \
       [("under", a, b) for a in (1, 2, 3, 5) for b in (3, 5, 7, 9)]
rows = []
for bk in BOOKS + (None,):
    for kind, a, b in GRID:
        chg = run(kind, a, b, books=(bk,) if bk else None)
        if not chg: continue
        s = score(chg)
        rows.append(dict(book=bk or "all four", kind=kind, a=a, b=b, **s, h1=score(chg, lambda x: x["h1"]), h2=score(chg, lambda x: not x["h1"]),
                         rep=score(chg, lambda x: not x["live"]), liv=score(chg, lambda x: x["live"])))
pickle.dump(rows, open(os.path.join(OUT, "bench.pkl"), "wb"))
nL = sum(x["lost"] for x in X); nW = len(X) - nL
print(f"{len(rows)} rule settings on {len(X)} trades ({nL} lost, {nW} won)")
def show(r):
    return (f"{r['book']:10s} {r['kind']:8s} a={r['a']:<4} b={str(r['b']):5s} winners touched {r['w_touched']:3d} (cost {r['w_cost']:+7.1f}, {r['w_to_loss']} made losers) | "
            f"losers smaller {r['l_better']:3d} larger {r['l_worse']:3d} turned winner {r['l_to_win']:2d} gain {r['l_gain']:+7.1f} | net {r['net']:+7.1f} | halves {r['h1']['net']:+6.1f} {r['h2']['net']:+6.1f} | replay {r['rep']['net']:+6.1f} live {r['liv']['net']:+6.1f}")
print("\n-- A. settings that touch NO winning trade, by loss saved")
z = sorted([r for r in rows if r["w_touched"] == 0 and r["l_touched"] > 0], key=lambda r: -r["net"])
for r in z[:25]: print(show(r))
print(len(z), "settings touch no winner;", sum(1 for r in z if r["net"] > 0), "of them save anything")
print("\n-- B. settings that touch at most 2 winners and cost them under 5 points in all, by net")
z = sorted([r for r in rows if 0 < r["w_touched"] <= 2 and r["w_cost"] > -5 and r["w_to_loss"] == 0], key=lambda r: -r["net"])
for r in z[:20]: print(show(r))
print("\n-- C. best by net whatever they do to winners (for the comparison only)")
for r in sorted(rows, key=lambda r: -r["net"])[:15]: print(show(r))
print("\n-- D. positive in both halves AND on replay AND on live, no winner made a loser, by net")
z = sorted([r for r in rows if min(r["h1"]["net"], r["h2"]["net"], r["rep"]["net"], r["liv"]["net"]) > 0 and r["w_to_loss"] == 0], key=lambda r: -r["net"])
for r in z[:25]: print(show(r))
print(len(z), "settings")
