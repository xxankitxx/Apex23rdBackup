from ck import *
b0, b1, r1 = base()
out = {}
for nm, by in (("four", b0), ("BG", b1)):
    print("==", nm)
    for bd in BANDS:
        for bk in ["ALL", "ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]:
            rs = [100 * (float(x["exit"]) / float(x["entry"]) - 1) for d in DAYS if band(d) == bd for x in by[d] if bk in ("ALL", x["src"])]
            if not rs: continue
            rs = np.array(rs)
            rec = {"n": len(rs), "lost": int((rs <= 0).sum()), "mean": round(float(rs.mean()), 2), "median": round(float(np.median(rs)), 2), "big20": int((rs >= 20).sum()), "sum": round(float(rs.sum()), 1)}
            out["%s|%s|%s" % (nm, bd, bk)] = rec
            print("%-4s days %d %-10s" % (bd, NB[bd], bk), rec)
print("== B+G refusals by band")
for bd in BANDS:
    rr = [r for r in r1 if band(r["day"]) == bd]
    for kind in ("B", "G: Leader", "G: a family"):
        q = [r["ret_pct"] for r in rr if r["rule"].startswith(kind)]
        if q: print(bd, kind, "n", len(q), "losers", sum(x <= 0 for x in q), "sum ret", round(sum(q), 1), "best", max(q), "worst", min(q))
        out["ref|%s|%s" % (bd, kind)] = q
# theta of BG trades
print("== theta_pct_min of B+G trades")
rows = []
for d in DAYS:
    for x in b1[d]:
        f = BK.FE.get((d, x["src"], round(float(x["t_in"]))))
        if f: rows.append((f["theta_pct_min"], 100 * (float(x["exit"]) / float(x["entry"]) - 1), x["src"], band(d), f["tod"]))
print("with feat", len(rows), "of", sum(len(b1[d]) for d in DAYS))
th = np.array([r[0] for r in rows]); rt = np.array([r[1] for r in rows])
print("theta quantiles", np.round(np.nanquantile(th, [0, .1, .25, .5, .75, .9, 1]), 4))
for lo, hi in ((-9, -0.2), (-0.2, -0.08), (-0.08, -0.04), (-0.04, -0.03), (-0.03, -0.025), (-0.025, -0.02), (-0.02, -0.015), (-0.015, 0)):
    k = (th > lo) & (th <= hi)
    if k.sum(): print("theta (%.3f, %.3f] n %3d lost %3d mean %6.2f big %d" % (lo, hi, k.sum(), (rt[k] <= 0).sum(), rt[k].mean(), (rt[k] >= 20).sum())); out["theta|%s|%s" % (lo, hi)] = [int(k.sum()), int((rt[k] <= 0).sum()), round(float(rt[k].mean()), 2)]
td = np.array([r[4] for r in rows])
for lo, hi in ((9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 16)):
    k = (td >= lo) & (td < hi); print("hour %d-%d n %3d lost %3d mean %6.2f big %d" % (lo, hi, k.sum(), (rt[k] <= 0).sum(), rt[k].mean(), (rt[k] >= 20).sum()))
json.dump(out, open(os.path.join(HERE, "describe.json"), "w"), indent=1)
