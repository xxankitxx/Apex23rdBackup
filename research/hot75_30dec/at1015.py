"""30 Dec 2026, owner's second question: one or two paper books with 4+ finished trades and at least 75 % won join the live pair
from 10:15; they leave below 75 %. fixed = chosen once at 10:15; rolling = any book that qualifies later may take an empty place."""
import sys, numpy as np
sys.path.insert(0, "D:/ApexOptions/research/hot75_30dec")
import run as H
from run import X, C, days, al, h, PAIR, books, at, rec, rate
def ok(b, d, t): r = rec(b, d, t); return len(r) >= 4 and rate(r) >= .75
def pick(d, t, n, skip=()):
    c = [b for b in books if b not in skip and ok(b, d, t)]
    return sorted(c, key=lambda b: (-rate(rec(b, d, t)), -len(rec(b, d, t)), -np.mean(rec(b, d, t)), b))[:n]
def day(d, n, roll, drop=True):
    T = at(d, "10:15"); ex = None; free = 0; out = []; used = set()
    for a, _, b, z, x in sorted((t[0], PAIR.index(b) if b in PAIR else 9, b, t[1], t[2]) for b in list(PAIR) + books for t in X[b].get(d, ())):
        if a <= free: continue
        if b not in PAIR:
            if a < T or not n: continue
            if ex is None: ex = pick(d, T, n)
            if drop: ex = [e for e in ex if rate(rec(e, d, a)) >= .75]
            if roll and len(ex) < n: ex += pick(d, a, n - len(ex), ex)
            if b not in ex: continue
            used.add(b)
        out.append((x, b, a)); free = z
    return out, used
def line(nm, dd, **k):
    r = {d: day(d, **k) for d in dd}; s = C.stat({d: [x for x, *_ in v[0]] for d, v in r.items()}); e = [x for v in r.values() for x, b, _ in v[0] if b not in PAIR]
    print(f"{nm:34} lost {s['lost']:3}/{s['n']:3} {s['rate']:.0f} % | days lost {s['dlost']:2} worst {s['wd']:+.0f} % | Rs lakh {s['fresh']:+.2f} w/o best 3 {s['no3']:+.2f} | extras lost {sum(x<=0 for x in e)}/{len(e)} avg {np.mean(e) if e else 0:+.2f} %, traded on {sum(bool(v[1]) for v in r.values())} days")
    return r
no17 = [d for d in al if days[d] != "2026-11-17"]
for lab, dd in (("ALL 30", al), ("FIRST 15", al[:h]), ("LAST 15", al[h:]), ("WITHOUT 17 NOV", no17)):
    print("\n" + lab); line("pair alone", dd, n=0, roll=False)
    for n in (1, 2):
        line(f"{n} book, chosen at 10:15", dd, n=n, roll=False); line(f"{n} book, any time from 10:15", dd, n=n, roll=True)
    line("2 books at 10:15, never removed", dd, n=2, roll=False, drop=False)
print("\nqualifying books at 10:15, per day:", [len(pick(d, at(d, "10:15"), 99)) for d in al])
print("\nEVERY book with 4+ finished trades at 10:15: what it did afterwards")
G = {}
for d in al:
    T = at(d, "10:15")
    for b in books:
        r = rec(b, d, T); l = [t[2] for t in X[b].get(d, ()) if t[0] >= T]
        if len(r) >= 4 and l: G.setdefault("75 % or more" if rate(r) >= .75 else "50-75" if rate(r) >= .5 else "under 50", []).append((d, l))
for g, v in G.items():
    a = np.concatenate([l for _, l in v]); print(f"  {g:13} book-days {len(v):3} on {len({d for d,_ in v})} days | next trade won {sum(l[0]>0 for _,l in v)}/{len(v)} = {100*np.mean([l[0]>0 for _,l in v]):.0f} % | later trades won {100*(a>0).mean():.0f} % avg {a.mean():+.2f} %")
print("\nday by day, 2 books at 10:15 (day result %, pair alone %, extras)")
P = lambda v: 100 * (np.prod([1 + x / 100 for x, *_ in v]) - 1)
for d in al:
    v, u = day(d, 2, False)
    if u: print("  ", days[d], f"{P(v):+6.1f} | {P(day(d, 0, False)[0]):+6.1f} |", ", ".join(f"{b} {sum(x>0 for x,c,_ in v if c==b)}/{sum(c==b for _,c,_ in v)}" for b in sorted(u)))
