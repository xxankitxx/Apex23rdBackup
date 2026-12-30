"""The one test bench. A mechanism is a function policy(s) called at every second that has a new signal while the account is FLAT.
It returns None (skip) or (k, exit): take s.sigs[k] with that exit. All in, one position, a fresh Rs 1 lakh each day.

s.day, s.t (seconds since 09:15), s.min (minutes since 09:15), s.facts {expiry, eve, weekday 0=Mon, gap}
s.sigs   the signals of THIS second: list of Sig(book, rr 'CE'/'PE', f)   f: rv15_spot breadth_dir vix er60 range_vs_norm day_move vwap_side_with
         gex_regime spread_pct mv300 agree_same agree_other regime  (any may be None)
s.done   every paper book's trades FINISHED by now today, in order of finishing: list of Tr(book, rr, i, o, r)   i,o seconds, r % after costs, own exit
s.live   paper trades still open now: list of Op(book, rr, i)            (their results are not known yet)
s.recent signals of the last 15 minutes: list of Op(book, rr, i)
s.mine   the account's own finished trades today: list of My(book, rr, exit, i, o, r);  s.pnl = the account's day so far in %
s.spot, s.straddle   one value a minute, complete minutes only (NaN possible)
s.past   earlier sessions, oldest first: list of (day, facts, {book: [r, r, ...]})
Exits are the 25 names in EXITS; 'own' = the book's own exit. 'wait for' exits ignore the book's exit and can run to 15:25.
Nothing about the outcome of a signal or an open trade is reachable from s. Do not try to get round that."""
import sys, pickle, importlib.util, numpy as np
from collections import namedtuple
from bisect import bisect_right
HERE = "D:/ApexOptions/research/sweet50/"
Sig = namedtuple("Sig", "book rr f"); Tr = namedtuple("Tr", "book rr i o r"); Op = namedtuple("Op", "book rr i"); My = namedtuple("My", "book rr exit i o r")
EXITS = ['own', 'sell +3', 'sell +5', 'sell +8', 'sell +10', 'sell +15', 'sell +20', 'sell +30', 'sell +5, stop -10', 'sell +8, stop -10', 'sell +10, stop -10', 'sell +15, stop -10', 'sell +20, stop -10', 'stop -5', 'stop -10', 'after +5 keep +1', 'after +10 keep +3', 'wait for +3, stop -30', 'wait for +5, stop -30', 'wait for +8, stop -30', 'wait for +10, stop -30', 'wait for +3, no stop', 'wait for +5, no stop', 'wait for +8, no stop', 'wait for +10, no stop']
EI = {e: i for i, e in enumerate(EXITS)}
class S: __slots__ = ("day", "t", "min", "facts", "sigs", "done", "live", "recent", "mine", "pnl", "spot", "straddle", "past")
_c = {}
def load(name="open"):
    if name not in _c:
        P = pickle.load(open(HERE + name + ".pkl", "rb"))
        for d in P["days"]:
            D = P["data"][d]; R = D["rows"]; g = {}
            for r in R: g.setdefault(r[0], []).append(r)
            D["groups"] = sorted(g.items()); D["ops"] = [Op(r[1], r[2], r[0]) for r in R]; D["is"] = [r[0] for r in R]
            f = sorted((Tr(r[1], r[2], r[0], int(r[4][0]), float(r[3][0])) for r in R), key=lambda x: x.o); D["fin"] = f; D["os"] = [x.o for x in f]; D["ends"] = [int(r[4][0]) for r in R]
            e = {}
            for r in R: e.setdefault(r[1], []).append(float(r[3][0]))
            D["sum"] = e
        _c[name] = P
    return _c[name]
def run(make, name="open", days=None):
    """make() -> a new policy. Returns {day: [My, ...]} in day order; the policy sees all sessions of the pack in order."""
    P = load(name); pol = make(); out = {}; past = []
    for d in P["days"]:
        D = P["data"][d]
        if days is None or d in days:
            free = -1; mine = []; cap = 1.0
            for t, g in D["groups"]:
                if t <= free or t > 21600: continue                         # no buying after 15:15
                s = S(); s.day, s.t, s.min, s.facts = d, t, t // 60, dict(D["facts"]); s.sigs = [Sig(r[1], r[2], dict(r[5])) for r in g]
                s.done = D["fin"][:bisect_right(D["os"], t)]; n = bisect_right(D["is"], t - 1)
                a = bisect_right(D["is"], t - 901); s.recent = D["ops"][a:n]; s.live = [D["ops"][q] for q in range(n) if D["ends"][q] > t]
                s.mine = list(mine); s.pnl = 100 * (cap - 1); s.spot = D["spot"][:t // 60].copy(); s.straddle = D["straddle"][:t // 60].copy(); s.past = past
                a = pol(s)
                if a is None: continue
                k, e = a; r = g[k]; x = float(r[3][EI[e]]); o = int(r[4][EI[e]]); mine.append(My(r[1], r[2], e, t, o, x)); cap *= 1 + x / 100; free = o
            out[d] = mine
        past = past + [(d, dict(D["facts"]), D["sum"])]
    return out
def stat(res, days=None):
    v = {d: m for d, m in res.items() if days is None or d in days}; a = np.array([x.r for m in v.values() for x in m]); D = np.array([100 * (np.prod([1 + x.r / 100 for x in m]) - 1) for m in v.values()])
    if not len(a): return dict(score=-9., n=0, lost=0, rate=0., dwon=0, dlost=0, quiet=len(D), worst=0., money=0., no3=0., avg=0.)
    tr = np.array([bool(m) for m in v.values()]); s = np.minimum(D, 30).sum() / 100 - .05 * (D < 0).sum()
    if tr.mean() < .5: s -= 1                                                # silent more than half the days
    return dict(score=float(s), n=len(a), lost=int((a <= 0).sum()), rate=float(100 * (a <= 0).mean()), dwon=int((D > 0).sum()), dlost=int((D < 0).sum()), quiet=int((~tr).sum()), worst=float(D.min()), money=float(D.sum() / 100), no3=float(np.sort(D)[:-3].sum() / 100), avg=float(a.mean()))
def line(n, s): return f"{n[:58]:58} score {s['score']:+5.2f} | lost {s['lost']:3}/{s['n']:3} {s['rate']:3.0f} % | days won {s['dwon']:2} lost {s['dlost']:2} quiet {s['quiet']:2} worst {s['worst']:+4.0f} % | Rs lakh {s['money']:+5.2f} w/o best 3 {s['no3']:+5.2f}"
def pair():
    def p(s):
        for b in ("apex_edge", "spot_orb45"):
            for k, x in enumerate(s.sigs):
                if x.book == b: return k, "own"
    return p
def mechs(path):
    sp = importlib.util.spec_from_file_location("m_" + str(abs(hash(path))), path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.MECHS
def _one(a):
    path, i, name = a
    try: return i, run(mechs(path)[i]["make"], name)
    except Exception as e: return i, repr(e)
def everything(path, name="open", procs=2):
    from multiprocessing import Pool
    M = mechs(path)
    with Pool(procs) as P: R = dict(P.imap_unordered(_one, [(path, i, name) for i in range(len(M))]))
    return [(M[i], R[i]) for i in range(len(M))]
if __name__ == "__main__":                                                  # py -3.13 bench.py agent_1/mech.py
    P = load(); print(line("THE LIVE PAIR (to beat)", stat(run(pair)))); H = P["days"][:15]; Z = []
    for m, r in everything(HERE + sys.argv[1]):
        if isinstance(r, str): print(m["name"], "ERROR", r); continue
        Z.append((stat(r), m["name"], stat(r, H)["score"], stat(r, P["days"][15:])["score"]))
    for s, n, a, b in sorted(Z, key=lambda z: -z[0]["score"]): print(line(n, s), f"| halves {a:+.2f} {b:+.2f}")
