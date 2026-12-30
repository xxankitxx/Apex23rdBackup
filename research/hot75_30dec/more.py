"""Second look: without 17 Nov; and the owner's removal rule put on the live pair's own two books. Saved trades only."""
import sys, numpy as np
sys.path.insert(0, "D:/ApexOptions/research/hot75_30dec")
from run import *
no17 = [d for d in al if days[d] != "2026-11-17"]
print("WITHOUT 17 NOV"); show("pair alone", no17, n=0)
for k in (2, 3): show(f"two hot books, {k}+ trades", no17, k=k)
def bench(dd, lim, k, shadow=True):
    """a pair book rests for the day once it has k finished trades today and its rate is below lim"""
    out = {}; cut = []
    for d in dd:
        q = sorted((t[0], i, b, t[1], t[2]) for i, b in enumerate(PAIR) for t in X[b].get(d, ())); free = 0; r = []; off = set()
        for a, _, b, z, x in q:
            if a <= free: continue
            h_ = rec(b, d, a)
            if len(h_) >= k and rate(h_) < lim: off.add(b)
            if b in off: cut.append(x); continue
            r.append(x); free = z
        out[d] = r
    return C.stat(out), cut
print("\nTHE REMOVAL RULE ON THE PAIR'S OWN BOOKS")
for lab, dd in (("all", al), ("first half", al[:h]), ("second half", al[h:])):
    s = run(dd, n=0)[0]; print(f"{lab:12} no rule                    lost {s['lost']}/{s['n']} days {s['dlost']} worst {s['wd']:+.0f} Rs {s['fresh']:+.2f}")
    for k in (1, 2, 3):
        for lim in (.75, .5, .34):
            s, c = bench(dd, lim, k); print(f"{lab:12} below {lim:.0%} after {k}+ trades    lost {s['lost']}/{s['n']} {s['rate']:.0f} % days {s['dlost']} worst {s['wd']:+.0f} Rs {s['fresh']:+.2f} | refused {len(c)}: lost {sum(x<=0 for x in c)}, avg {np.mean(c) if c else 0:+.1f} %")
print("\nNEXT TRADE OF THE SAME PAIR BOOK, by its last result today")
for b in PAIR:
    w = [t2[2] for d in al for t1, t2 in zip(X[b].get(d, ()), X[b].get(d, ())[1:]) if t1[2] > 0]; l = [t2[2] for d in al for t1, t2 in zip(X[b].get(d, ()), X[b].get(d, ())[1:]) if t1[2] <= 0]
    print(b, "after a win: won", sum(x > 0 for x in w), "/", len(w), f"avg {np.mean(w) if w else 0:+.1f}", "| after a loss: won", sum(x > 0 for x in l), "/", len(l), f"avg {np.mean(l) if l else 0:+.1f}")
