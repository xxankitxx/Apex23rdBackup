"""30 Dec 2026, owner's third question: at 10:00 the day's top 2 by PROFIT among those with 75 %+ won join the live pair. One leaves when
its rate falls below 75 %, unless its own capital is up 80 % or more for the day: then it stays for as long as it is up 80 %."""
import sys, numpy as np
sys.path.insert(0, "D:/ApexOptions/research/hot75_30dec")
from run import X, C, days, al, h, PAIR, books, at, rec, rate
acc = [b for b in X if b.startswith(C.ACC) and b != "conductor"]
gain = lambda r: 100 * (np.prod([1 + x / 100 for x in r]) - 1)
def day(d, n=2, k=2, keep=80, who=books, late=False, hm="10:00"):
    T = at(d, hm); ex = None; free = 0; out = []; info = []; saved = 0
    pool = list(PAIR) + (list(who) if n else [])
    for a, _, b, z, x in sorted((t[0], PAIR.index(b) if b in PAIR else 9, b, t[1], t[2]) for b in pool for t in X[b].get(d, ())):
        if a <= free: continue
        if b not in PAIR:
            if a < T: continue
            if ex is None:
                R = {e: rec(e, d, T) for e in who}; c = [e for e, r in R.items() if len(r) >= k and rate(r) >= .75 and gain(r) > 0]
                ex = sorted(c, key=lambda e: (-gain(R[e]), e))[:n]; info = [(e, gain(R[e])) for e in ex]; star = set(ex)
            r = rec(b, d, a)
            if b in ex and rate(r) < .75:
                if keep and gain(r) >= keep: saved += 1
                else: ex.remove(b)
            if b not in ex and not (late and gain(r) >= 80): continue
        out.append((x, b)); free = z
    return out, info, saved
def line(nm, dd, **kw):
    r = {d: day(d, **kw) for d in dd}; s = C.stat({d: [x for x, _ in v[0]] for d, v in r.items()}); e = [x for v in r.values() for x, b in v[0] if b not in PAIR]
    print(f"{nm:44} lost {s['lost']:3}/{s['n']:3} {s['rate']:.0f} % | days lost {s['dlost']:2} worst {s['wd']:+.0f} % | Rs lakh {s['fresh']:+.2f} w/o best 3 {s['no3']:+.2f} | extras lost {sum(x<=0 for x in e)}/{len(e)} avg {np.mean(e) if e else 0:+.2f} % | trades kept by the +80 % rule {sum(v[2] for v in r.values())}")
no17 = [d for d in al if days[d] != "2026-11-17"]
print("accounts available as contenders:", len(acc))
for lab, dd in (("ALL 30", al), ("FIRST 15", al[:h]), ("LAST 15", al[h:]), ("WITHOUT 17 NOV", no17)):
    print("\n" + lab); line("pair alone", dd, n=0)
    for k in (1, 2, 4): line(f"top 2 books, {k}+ finished trades", dd, k=k)
    line("2+, without the +80 % rule", dd, keep=0); line("2+, one book", dd, n=1)
    line("2+, and any book joins once it is up 80 %", dd, late=True)
    line("2+, books and conductors", dd, who=books + acc)
print("\nbooks up 80 % or more at some point in the day, then their later trades that day")
v = []; bd = set()
for d in al:
    for b in books:
        for t in X[b].get(d, ()):
            r = rec(b, d, t[0])
            if r and gain(r) >= 80: v.append(t[2]); bd.add((d, b))
print(f"  {len(bd)} book-days on {len({d for d,_ in bd})} days: {len(v)} trades, won {100*np.mean([x>0 for x in v]):.0f} %, avg {np.mean(v):+.2f} %, days {sorted({days[d] for d,_ in bd})}")
print("\nday by day, 2+ trades (result %, pair alone %, picks with their gain at 10:00, extras won)"); P = lambda o: gain([x for x, _ in o]); bw = [0, 0]
for d in al:
    o, i, _ = day(d); p = P(day(d, n=0)[0]); e = [(x, b) for x, b in o if b not in PAIR]
    if e: bw[int(P(o) < p)] += 1; print("  ", days[d], f"{P(o):+6.1f} | {p:+6.1f} |", ", ".join(f"{b} {g:+.0f} %: {sum(x>0 for x,c in e if c==b)}/{sum(c==b for _,c in e)}" for b, g in i))
print("days better, worse:", bw)
