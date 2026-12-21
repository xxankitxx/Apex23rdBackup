from ck import *
from itertools import combinations
TH = BK.THR; jobs = []
WIN = {"morning": (0, 11), "midday": (11, 13), "afternoon": (13, 24)}
def b_tod(thr_by, who="lead", bands=None):
    """filter B with its own line per time window (None = off in that window)"""
    def rule(day, trig, m, t, closed, ctx):
        if bands and band(day) not in bands: return None
        h = BK.tod(trig)
        for w, (lo, hi) in WIN.items():
            if lo <= h < hi:
                thr = thr_by.get(w, TH)
                return B(thr, who=who)(day, trig, m, t, closed, ctx) if thr else None
    return rule
def hour_rule(lo, hi, who=None, bands=None):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        if bands and band(day) not in bands: return None
        if lo <= BK.tod(trig) < hi: return "C: no entry %g-%g" % (lo, hi)
    return rule
W = list(WIN)
for n in (1, 2):
    for s in combinations(W, n):
        jobs.append(("B only in the %s" % "+".join(s), both(G(), b_tod({w: (TH if w in s else None) for w in W}))))
for w in W:
    for thr in (13.5, 14.0, 14.25, 14.75, 15.0, 15.5, 16.0, 17.0):
        jobs.append(("B line %.2f in the %s (else 14.53)" % (thr, w), both(G(), b_tod({w: thr}))))
for who in ("family", "all"):
    jobs.append(("B for %s books, all day" % who, both(G(), b_tod({}, who=who))))
    for w in W:
        jobs.append(("B for %s books in the %s, Leader else" % (who, w), both(G(), B(), b_tod({x: (TH if x == w else None) for x in W}, who=who))))
for w in W:
    jobs.append(("B only on d57 and only in the %s" % w, both(G(), b_tod({x: (TH if x == w else None) for x in W}, bands=("d57",)))))
    jobs.append(("B on d57 all day, on d34 only in the %s" % w, both(G(), b_tod({}, bands=("d57",)), b_tod({x: (TH if x == w else None) for x in W}, bands=("d34",)))))
HRS = [(9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 16)]
BOOKS = {"all": None, "lead": ("ts_c20_9y",), "brk": ("noise_brk",), "pull": ("apex_edge",)}
for lo, hi in HRS:
    for w, who in BOOKS.items():
        jobs.append(("BG + no entry %d-%d [%s]" % (lo, hi, w), both(BK.bg(), hour_rule(lo, hi, who))))
for bd in BANDS:
    jobs.append(("BG + no entry 11-12 on %s [all]" % bd, both(BK.bg(), hour_rule(11, 12, None, (bd,)))))
    jobs.append(("BG + no entry 14-16 on %s [all]" % bd, both(BK.bg(), hour_rule(14, 16, None, (bd,)))))
if __name__ == "__main__":
    run_jobs(jobs, "res_s4.json")
