from ck import *
from itertools import combinations
jobs = []
TH = BK.THR
def bgb(thr_by=None, lead_by=None, fam_by=None, b_on=None, g_on=None):
    """B + G with per-band settings; missing band -> standard."""
    rules = {}
    for bd in BANDS:
        thr = (thr_by or {}).get(bd, TH); lr = (lead_by or {}).get(bd, 60); fr = (fam_by or {}).get(bd, 30)
        parts = []
        if g_on is None or bd in g_on: parts.append(G(lr, fr))
        if (b_on is None or bd in b_on) and thr: parts.append(B(thr))
        rules[bd] = both(*parts) if parts else None
    return by_band(rules)
# 1. B line by band
for bd in BANDS:
    iv = lead_iv(bd); qs = [round(float(np.quantile(iv, q)), 2) for q in (.1, .2, .3, .4, .5, .6)]
    print(bd, "Leader IV n", len(iv), "min", round(iv[0], 2), "quantiles 10..60", qs)
    for thr in sorted(set(qs + [13.5, 14.0, 14.25, 14.75, 15.0, 15.5, 16.0])):
        if thr <= iv[0] and thr < TH: continue
        jobs.append(("B line %.2f on %s (else 14.53)" % (thr, bd), bgb(thr_by={bd: thr})))
# 2. rest minutes by band
for bd in BANDS:
    for lr in (0, 30, 45, 75, 90, 120):
        jobs.append(("Leader rest %d min on %s (else 60)" % (lr, bd), bgb(lead_by={bd: lr})))
    for fr in (0, 15, 45, 60):
        jobs.append(("family-twice rest %d min on %s (else 30)" % (fr, bd), bgb(fam_by={bd: fr})))
# 3. on / off by band
subs = [c for n in range(0, 5) for c in combinations(BANDS, n)]
for s in subs:
    if len(s) == 4: continue
    nm = "+".join(s) or "none"
    jobs.append(("B only on [%s], G everywhere" % nm, bgb(b_on=s)))
    jobs.append(("G only on [%s], B everywhere" % nm, bgb(g_on=s)))
    jobs.append(("B + G only on [%s]" % nm, bgb(b_on=s, g_on=s)))
if __name__ == "__main__":
    run_jobs(jobs, "res_s3.json")
