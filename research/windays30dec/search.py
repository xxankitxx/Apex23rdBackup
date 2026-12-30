"""Fixed before any result. For every book: 24 entry rules x 25 exits x 10 stop-for-the-day rules, then up to four books together under one set of rules.
Goal used for choosing: winning days minus two times losing days (a silent day counts 0), money above zero, trades on at least 40 % of days; tie: money.
Rs 1 lakh fresh each day, all in, one position at a time, first signal wins. Judged: (a) both halves swapped, (b) walking forward, refit every 4 days.
Same procedure on the luck table (random minute, random side)."""
import sys, pickle, numpy as np, collections, time, zlib
from multiprocessing import Pool
R = "D:/ApexOptions/research/windays30dec/"; T = pickle.load(open(R + "table.pkl", "rb")); DAYS = T["days"]; W = T["W"]; NX = T["ex"]; ND = len(DAYS); DI = {d: n for n, d in enumerate(DAYS)}
g = lambda k, f: (lambda r: r[6].get(k) is not None and f(r[6][k]))
FL = {"every signal": lambda r: True, "fast market": g("rv15_spot", lambda v: v >= 10), "slow market": g("rv15_spot", lambda v: v < 10), "big stocks 60 %+": g("breadth_dir", lambda v: v >= .6), "big stocks 80 %+": g("breadth_dir", lambda v: v >= .8),
 "VIX 16+": g("vix", lambda v: v >= 16), "VIX under 16": g("vix", lambda v: v < 16), "trending hour": g("er60", lambda v: v >= .15), "wide day": g("range_vs_norm", lambda v: v >= 1), "narrow day": g("range_vs_norm", lambda v: v < 1),
 "before 10:30": lambda r: r[3] < 4500, "from 10:30": lambda r: r[3] >= 4500, "before 12": lambda r: r[3] < 9900, "from 12": lambda r: r[3] >= 9900, "calls": lambda r: r[2] == "CE", "puts": lambda r: r[2] == "PE",
 "no expiry day": lambda r: not W[r[0]]["exp"], "expiry day only": lambda r: W[r[0]]["exp"], "no eve": lambda r: not W[r[0]]["eve"], "no expiry, no eve": lambda r: not (W[r[0]]["eve"] or W[r[0]]["exp"]),
 "tight spread": g("spread_pct", lambda v: v <= .2), "right side of VWAP": g("vwap_side_with", bool), "3+ books agree": g("agree_same", lambda v: v >= 3), "with the day's move": g("day_move", lambda v: v > 0)}
NF = list(FL); DR = ["no stop", "one trade", "two trades", "stop after a win", "stop after a win or 2 losses", "stop after a loss", "stop at +3 %", "stop at +5 %", "stop at +10 %", "stop at +3 % or -10 %"]
def rules(s):                                                 # day result under each stop-for-the-day rule
    if not s: return [np.nan] * 10
    m = 1.; w = l = 0; out = [None] * 10; n = 0
    for x in s:
        m *= 1 + x / 100; n += 1; w += x > 0; l += x <= 0; p = 100 * (m - 1)
        for q, c in ((1, n == 1), (2, n == 2), (3, w), (4, w or l >= 2), (5, l), (6, p >= 3), (7, p >= 5), (8, p >= 10), (9, p >= 3 or p <= -10)):
            if out[q] is None and c: out[q] = p
    return [p if v is None else v for v in out]
def walk(legs):                                               # legs = list of (i, order, j, ret)
    legs.sort(); free = -1; s = []
    for i, _, j, r in legs:
        if i >= free: s.append(r); free = j
    return s
def table(name):
    X = T.get(name)
    if name == "luck":
        f = collections.defaultdict(list); [f[(r[0], r[1])].append(r[6]) for r in T["real"]]; rg = np.random.default_rng(3)
        X = [r[:6] + (f[(r[0], r[1])][rg.integers(len(f[(r[0], r[1])]))],) for r in X if f.get((r[0], r[1]))]
    n = collections.defaultdict(set); [n[r[1]].add(r[0]) for r in X]; c = collections.Counter(r[1] for r in X)
    bk = sorted(b for b in n if c[b] >= 20 and len(n[b]) >= 12 and b not in ("RAW", "random_entry")); G = collections.defaultdict(list); [G[r[1]].append(r) for r in X]; return bk, G
def singles(a):
    name, fn = a; bk, G = CACHE[name]; f = FL[fn]; out = np.full((len(bk), len(NX), 10, ND), np.nan, np.float32); L = {}
    for bi, b in enumerate(bk):
        per = collections.defaultdict(list); [per[DI[r[0]]].append(r) for r in G[b] if f(r)]
        for d, v in per.items():
            for e in range(len(NX)):
                l = [(r[3], 0, r[5][e][1], r[5][e][0]) for r in v]; L[(b, e, d)] = l; out[bi, e, :, d] = rules(walk(list(l)))
    return fn, out, L
def score(M, tr):                                             # M[..., day]
    x = M[..., tr]; win = (x > 0).sum(-1); lose = (x <= 0).sum(-1); mon = np.nansum(x, -1)
    s = win - 2. * lose + np.clip(mon, -999, 999) / 1e4; return np.where((mon > 0) & (win + lose >= .4 * len(tr)), s, -1e9)
MEMO = {}
def full(L, g2, e):                                           # day results of a group on every day, kept so no group is walked twice
    k = (tuple(g2), e)
    if k not in MEMO:
        M = np.full((10, ND), np.nan)
        for d in range(ND): M[:, d] = rules(walk([(l[0], n) + l[2:] for n, b in enumerate(g2) for l in L.get((b, e, d), ())]))
        MEMO[k] = M
    return MEMO[k]
def pick(a):                                                  # best group of up to 4 books for one entry rule, on training days only
    name, fn, trs, want = a; _, S, L = STORE[(name, fn)]; bk = CACHE[name][0]; res = []
    for tr in trs:
        tr = list(tr); sc = score(S, tr) if want == "days" else np.where(score(S, tr) > -1e8, np.nansum(S[..., tr], -1), -1e9); best = (-1e10,)
        for e in range(len(NX)):
            q = sc[:, e, :].max(1); top = [k for k in np.argsort(-q)[:12] if q[k] > -1e8]
            if not top: continue
            cur = [bk[top[0]]]; cs = q[top[0]]; row = S[top[0], e]
            for _ in range(3):
                bb = None
                for k in top:
                    if bk[k] in cur: continue
                    g2 = cur + [bk[k]]; M = full(L, g2, e)
                    v = score(M, tr) if want == "days" else np.where(score(M, tr) > -1e8, np.nansum(M[:, tr], -1), -1e9)
                    if v.max() > cs + 1e-9 and (bb is None or v.max() > bb[0]): bb = (v.max(), g2)
                if bb is None: break
                cs, cur = bb
            M = full(L, cur, e)
            v = score(M, tr) if want == "days" else np.where(score(M, tr) > -1e8, np.nansum(M[:, tr], -1), -1e9); k = int(v.argmax())
            if v[k] > best[0]: best = (float(v[k]), cur, fn, NX[e], DR[k], M[k])
        res.append(best)
    return res
def one(fn_name):                                             # everything for one (table, entry rule): keeps the data inside one process
    name, fn = fn_name; global STORE; MEMO.clear(); STORE = {(name, fn): singles((name, fn))}; S = STORE[(name, fn)][1]
    h = ND // 2; trs = [range(ND), range(h), range(h, ND)] + [range(k) for k in range(16, ND, 4)]; out = {w: pick((name, fn, trs, w)) for w in ("days", "money")}
    sg = [(lambda sc: (lambda k: (float(sc[k]), CACHE[name][0][k[0]], fn, NX[k[1]], DR[k[2]], S[k]))(np.unravel_index(sc.argmax(), sc.shape)))(score(S, list(range(ND)))) ]
    return name, fn, out, sg
CACHE = {}
def init(w): 
    global CACHE
    CACHE = {w: table(w)}
def ln(v, ds=None):
    x = v if ds is None else v[list(ds)]; w = int((x > 0).sum()); l = int((x <= 0).sum()); n = len(x); return f"won {w:2} lost {l:2} silent {n-w-l:2} of {n} | Rs lakh {np.nansum(x)/100:+6.2f} | worst day {np.nanmin(x) if w+l else 0:+6.1f} | middle winning day {np.median(x[x>0]) if w else 0:+5.1f}"
if __name__ == "__main__":
    t = time.time(); which = sys.argv[1]; init(which); print(which, len(CACHE[which][0]), "books and conductors;", len(CACHE[which][0]) * len(NF) * len(NX) * 10, "single settings")
    with Pool(8, initializer=init, initargs=(which,)) as P: A = P.map(one, [(which, f) for f in NF], chunksize=1)
    h = ND // 2; sg = max((a[3][0] for a in A), key=lambda q: q[0]); print("best single book, all days:", sg[1:5], ln(sg[5]))
    keep = {}
    for w in ("days", "money"):
        B = lambda n: max((a[2][w][n] for a in A), key=lambda q: q[0]); print("\nCHOSEN FOR", w)
        b = B(0); keep[w] = b; print(" all days (hindsight):", b[1:5], "\n    ", ln(b[5])); 
        b = B(1); print(" chosen on first half:", b[1:5], "\n     first half ", ln(b[5], range(h)), "\n     UNSEEN half", ln(b[5], range(h, ND)))
        b = B(2); print(" chosen on second half:", b[1:5], "\n     second half", ln(b[5], range(h, ND)), "\n     UNSEEN half", ln(b[5], range(h)))
        v = np.full(ND, np.nan); seen = []
        for n, k in enumerate(range(16, ND, 4)): b = B(3 + n); seen.append((ln(b[5], range(k))[:24])); v[k:k + 4] = b[5][k:k + 4]
        print(" walking forward:", ln(v, range(16, ND))); print("   looked like at each choice:", seen)
    pickle.dump(keep, open(R + f"keep_{which}.pkl", "wb")); print("sec", round(time.time() - t))
