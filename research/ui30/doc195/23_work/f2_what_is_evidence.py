# Part F continued: what the "evidence" part of 7.E is made of, 10 seconds after contact, and how much the chance itself moves
import sys
src = open("D:/ApexOptions/research/ui30/doc195/23_work/f_split.py", encoding="utf-8").read(); exec(src[:src.index("for h, L in rows.items():")])
L = rows[10]; g0, e0 = np.array([x[1][0] for x in L], float), np.array([x[1][1] for x in L], float); g1, e1 = np.array([x[2][0] for x in L], float), np.array([x[2][1] for x in L], float)
n = lambda E: np.clip((E - mu[6:]) / sd[6:], -5, 5); C = (n(e1) - n(e0)) * b[7:]
names = "queue queue*spread queue_change speed step last_trade own opposite old_imb contact_s swing prior opening".split()
tot = C.sum(1); grp = {"last trade against the middle": [5], "speed and last step of the price": [3, 4], "order queue (all five readings)": [0, 1, 2, 6, 7]}
print("evidence part on the odds scale, middle size %.3f" % np.median(np.abs(tot)))
for k, v in grp.items(): print("  %-36s share of its movement %.0f %%" % (k, np.cov(C[:, v].sum(1), tot)[0, 1] / tot.var(ddof=1) * 100))
P = (lambda G: (np.clip((G - mu[:6]) / sd[:6], -5, 5)) * b[1:7]); pl = (P(g1) - P(g0)).sum(1); print("place part on the odds scale, middle size %.3f" % np.median(np.abs(pl)))
f11, f00 = f(g1, e1), f(g0, e0); d = np.abs(f11 - f00) * 100; print("the chance itself moves in 10 seconds by: middle %.0f, ninth tenth %.0f points of 100; crosses 50 in %.0f of 100 visits" % (np.median(d), np.percentile(d, 90), ((f11 > .5) != (f00 > .5)).mean() * 100))
