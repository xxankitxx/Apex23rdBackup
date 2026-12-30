"""30 Dec 2026, the owner's idea: at 09:45 the two paper books winning more than 75 % of today's finished trades join the live
pair for the day; a book leaves when its rate for the day falls below 75 %. Saved trades only (data/paper), no replay.
Won = above zero after 0.52 % costs. One position at a time, all in, fresh Rs 1 lakh a day. The pair wins a tie."""
import sys, numpy as np
from datetime import datetime
sys.path.insert(0, "D:/ApexOptions/research/fewest30dec")
import count as C
X = C.load(); days = C.days; PAIR = ("apex_edge", "spot_orb45")
al = list(range(days.index("2026-11-17"), len(days))); h = len(al) // 2
books = [b for b in X if not b.startswith(C.ACC) and b not in C.SKIP and b not in PAIR]
at = lambda d, hm: datetime.fromisoformat(f"{days[d]}T{hm}:00+05:30").timestamp()
def rec(b, d, t): return [x[2] for x in X[b].get(d, ()) if x[1] <= t]
rate = lambda r: sum(x > 0 for x in r) / len(r) if r else None
def choose(d, t, k, n, how, rng):
    R = {b: rec(b, d, t) for b in books}; R = {b: r for b, r in R.items() if len(r) >= k}
    if how == "hot": c = [b for b, r in R.items() if rate(r) > .75]; c.sort(key=lambda b: (-rate(R[b]), -len(R[b]), -np.mean(R[b]), b)); return c[:n]
    if how == "cold": c = [b for b, r in R.items() if rate(r) < .25]
    else: c = list(R)
    return [c[i] for i in rng.permutation(len(c))[:n]]
def day(d, k=2, n=2, how="hot", refill=False, hm="09:45", drop=True, rng=None, who=None):
    """-> [(result, is an extra)], extras picked"""
    T = at(d, hm); ex = None; out = []; free = 0; gone = set(); picked = []
    q = sorted((t[0], PAIR.index(b) if b in PAIR else 9, b, t[1], t[2]) for b in list(PAIR) + books for t in X[b].get(d, ()))
    for a, _, b, z, x in q:
        if a <= free: continue
        if b not in PAIR:
            if a < T or n == 0: continue
            if ex is None: ex = choose(d, T, k, n, how, rng); picked += ex
            if drop:
                bad = [e for e in ex if (rate(rec(e, d, a)) or 0) < .75]
                if bad:
                    gone |= set(bad); ex = [e for e in ex if e not in bad]
                    if refill: new = [e for e in choose(d, a, k, 99, how, rng) if e not in gone and e not in ex][:n - len(ex)]; ex += new; picked += new
            if b not in ex: continue
        out.append((x, b not in PAIR)); free = z
        if who is not None: who.append((d, b, x))
    return out, picked
def run(dd, seed=0, **kw):
    rng = np.random.default_rng(seed); r = {d: day(d, rng=rng, **kw) for d in dd}
    s = C.stat({d: [x for x, _ in v[0]] for d, v in r.items()}); e = [x for v in r.values() for x, q in v[0] if q]; p = [x for v in r.values() for x, q in v[0] if not q]
    return s, e, p, sum(bool(v[1]) for v in r.values())
def show(nm, dd, **kw):
    s, e, p, k = run(dd, **kw)
    print(f"{nm:46} lost {s['lost']:3}/{s['n']:3} {s['rate']:3.0f} % | days lost {s['dlost']:2} worst {s['wd']:+5.0f} % | Rs lakh {s['fresh']:+5.2f} w/o best 3 {s['no3']:+5.2f} | extras lost {sum(x<=0 for x in e)}/{len(e)} avg {np.mean(e) if e else 0:+.2f} % on {k} days | pair trades {len(p)}")
if __name__ == "__main__":
    print(len(al), "sessions", days[al[0]], days[-1], "| paper books", len(books))
    for lab, dd in (("ALL", al), ("FIRST HALF", al[:h]), ("SECOND HALF", al[h:])):
        print("\n" + lab); show("pair alone", dd, n=0)
        for k in (1, 2, 3): show(f"two hot books, {k}+ finished trades by 09:45", dd, k=k)
        show("same, 2+, empty place filled again", dd, k=2, refill=True)
        show("same, 2+, never removed", dd, k=2, drop=False)
        show("same, 3+, chosen at 10:30", dd, k=3, hm="10:30")
        for nm, how in (("two books at random (200 draws)", "any"), ("two COLD books, under 25 % (200 draws)", "cold")):
            r = [run(dd, seed=i, k=2, how=how, drop=False) for i in range(200)]
            print(f"{nm:46} lost {np.mean([x[0]['rate'] for x in r]):.0f} % | days lost {np.mean([x[0]['dlost'] for x in r]):.1f} | Rs lakh middle {np.median([x[0]['fresh'] for x in r]):+.2f}, 5-95 % {np.percentile([x[0]['fresh'] for x in r], 5):+.2f} to {np.percentile([x[0]['fresh'] for x in r], 95):+.2f} | extras lost {100*np.mean([np.mean([y<=0 for y in x[1]]) for x in r if x[1]]):.0f} %")
    print("\nDoes a hot morning carry on? every book with 2+ finished trades by 09:45, its later trades that day")
    G = {}
    for d in al:
        T = at(d, "09:45")
        for b in books:
            r = rec(b, d, T); l = [t[2] for t in X[b].get(d, ()) if t[0] >= T]
            if len(r) >= 2 and l: g = "over 75" if rate(r) > .75 else "50-75" if rate(r) >= .5 else "25-50" if rate(r) >= .25 else "under 25"; G.setdefault(g, []).append((d, l))
    for g, v in sorted(G.items()):
        a = np.concatenate([l for _, l in v]); print(f"  {g:9} book-days {len(v):4} on {len({d for d, _ in v}):2} days | next trade won {100*np.mean([l[0]>0 for _, l in v]):.0f} % | all later trades won {100*(a>0).mean():.0f} % avg {a.mean():+.2f} %")
    print("\nWhat the main version bought (2+ trades):"); w = []; [day(d, k=2, who=w) for d in al]
    for d, b, x in w:
        if b not in PAIR: print("  ", days[d], b, f"{x:+.1f} %")
    from collections import Counter
    print("books on 100 % or near at 09:45, per day:", [sum(1 for b in books if len(rec(b, d, at(d, "09:45"))) >= 2 and rate(rec(b, d, at(d, "09:45"))) > .75) for d in al])
