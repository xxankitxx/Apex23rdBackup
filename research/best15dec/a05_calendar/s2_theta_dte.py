from ck import *
import time
BOOKS = {"all": None, "lead": ("ts_c20_9y",), "orb": ("spot_orb45",), "pull": ("apex_edge",), "brk": ("noise_brk",), "notlead": ("spot_orb45", "apex_edge", "noise_brk"), "lead+brk": ("ts_c20_9y", "noise_brk")}
def theta_rule(thr, who):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        f = ctx["feat"]
        if f and np.isfinite(f["theta_pct_min"]) and f["theta_pct_min"] > thr: return "C: slow decay, theta over %.3f" % thr
    return rule
def dte_rule(n, who):   # refuse when days to expiry >= n
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        if DTE[day] >= n: return "C: %d+ days from expiry" % n
    return rule
def bands_rule(bs, who):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        if band(day) in bs: return "C: band %s" % band(day)
    return rule
import sys
PART = sys.argv[1]
t0 = time.time(); rows = []
jobs = []
_row = row
def row(name, rule): jobs.append((name, rule)); return None
rows.append(row("BG", BK.bg())); rows.append(row("four", None))
for thr in (-0.016, -0.018, -0.019, -0.020, -0.021, -0.022, -0.025, -0.030):
    for w, who in BOOKS.items():
        rows.append(row("BG+theta>%.3f refused [%s]" % (thr, w), both(BK.bg(), theta_rule(thr, who))))
for n in (6, 5, 4, 3, 1):
    for w, who in BOOKS.items():
        rows.append(row("BG+dte>=%d refused [%s]" % (n, w), both(BK.bg(), dte_rule(n, who))))
for bs in (("d57",), ("d1",), ("d34",), ("d1", "d57")):
    for w, who in BOOKS.items():
        rows.append(row("BG+band %s refused [%s]" % ("+".join(bs), w), both(BK.bg(), bands_rule(bs, who))))
# without B+G, for reference
for thr in (-0.018, -0.020, -0.022):
    rows.append(row("four+theta>%.3f refused [all]" % thr, theta_rule(thr, None)))
    rows.append(row("four+theta>%.3f refused [lead]" % thr, theta_rule(thr, BOOKS["lead"])))
for n in (6, 5):
    rows.append(row("four+dte>=%d refused [all]" % n, dte_rule(n, None)))
n = len(jobs); k = int(PART); jobs = jobs[k * 40:(k + 1) * 40]
rows = [_row(a, b) for a, b in jobs]
for r in rows: print(line(r))
store("res_s2.json", rows); print(len(rows), "of", n, "variants", round(time.time() - t0), "s")
