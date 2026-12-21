"""Stage 1: every candidate line picked on one half of the days, read on the other, both ways; then the same with shuffled results."""
import a7, json, os, sys
import numpy as np
BK = a7.BK
by, ref = BK.run(BK.CONDUCTORS["four"], BK.bg())
rows = []
for d in a7.DAYS:
    for x in by[d]:
        t = a7.raw(d, x["src"], x["t_in"]); assert t is not None
        rows.append({"day": d, "book": x["src"], "ret": float(x["ret_pct"]), "first": d in a7.FIRST, "r": a7.readings(d, x["src"], t)})
print("trades", len(rows), "lost", sum(r["ret"] <= 0 for r in rows))
json.dump(rows, open(os.path.join(a7.HERE, "rows.json"), "w"), indent=0)
allk = sorted({k for r in rows for k in r["r"]})
ret = np.array([r["ret"] for r in rows]); first = np.array([r["first"] for r in rows]); book = np.array([r["book"] for r in rows])
MIN_N, MIN_REF, MAX_FRAC = 10, 3, 0.5

# a line = (group, reading, direction). Pre-sort each once; shuffles only permute the results.
lines = []
for g in a7.BOOKS + ["all"]:
    gm = np.ones(len(rows), bool) if g == "all" else book == g
    for k in allk:
        v = np.array([r["r"].get(k, np.nan) for r in rows]); ok = gm & np.isfinite(v)
        ia, ib = np.where(ok & first)[0], np.where(ok & ~first)[0]
        if len(ia) < MIN_N or len(ib) < MIN_N or len(np.unique(v[ok])) < 2:
            continue
        for low in (True, False):
            lines.append((g, k, low, v, ia, ib))
print("lines tried", len(lines), "readings", len(allk))


def pick(v, idx, low, R):
    """on the choosing half: the cut that refuses the most lost growth, refusing no win of 20 %+, 3 trades to half the group."""
    o = idx[np.argsort(v[idx] if low else -v[idx], kind="stable")]; vv = v[o]; rr = R[o]
    cg = np.cumsum(np.log1p(rr / 100.0)); big = np.cumsum(rr >= 20.0); n = np.arange(1, len(o) + 1)
    okc = (n >= MIN_REF) & (n <= MAX_FRAC * len(o)) & (big == 0) & (cg < 0)
    okc[:-1] &= vv[:-1] != vv[1:]; okc[-1] = False
    if not okc.any():
        return None
    j = int(np.argmin(np.where(okc, cg, np.inf)))
    return 0.5 * (vv[j] + vv[j + 1]), j + 1, float(cg[j])


def read(v, idx, low, thr, R):
    m = (v[idx] < thr) if low else (v[idx] > thr); rr = R[idx][m]
    return {"n": int(m.sum()), "lost": int((rr <= 0).sum()), "won": int((rr > 0).sum()), "big": int((rr >= 20).sum()), "growth": float(np.log1p(rr / 100.0).sum())}


def passes(s):
    return s["n"] >= 2 and s["big"] == 0 and s["lost"] > s["won"] and s["growth"] < 0


def one(R, detail=False):
    nboth = nfwd = nrev = 0; out = []
    for g, k, low, v, ia, ib in lines:
        pa, pb = pick(v, ia, low, R), pick(v, ib, low, R)
        fa = passes(read(v, ib, low, pa[0], R)) if pa else False
        fb = passes(read(v, ia, low, pb[0], R)) if pb else False
        nfwd += fa; nrev += fb; nboth += fa and fb
        if detail:
            out.append({"book": g, "reading": k, "refuse": "under" if low else "over", "n_first": len(ia), "n_last": len(ib),
                        "cut_from_first": pa[0] if pa else None, "seen_on_last": read(v, ib, low, pa[0], R) if pa else None, "pass_first_to_last": bool(fa),
                        "cut_from_last": pb[0] if pb else None, "seen_on_first": read(v, ia, low, pb[0], R) if pb else None, "pass_last_to_first": bool(fb),
                        "own_first": read(v, ia, low, pa[0], R) if pa else None, "own_last": read(v, ib, low, pb[0], R) if pb else None})
    return nfwd, nrev, nboth, out


f, r, b, detail = one(ret, True)
print("real: first->last", f, "last->first", r, "both", b)
per = {}
for g in a7.BOOKS + ["all"]:
    dd = [x for x in detail if x["book"] == g]
    per[g] = {"lines": len(dd), "first_to_last": sum(x["pass_first_to_last"] for x in dd), "last_to_first": sum(x["pass_last_to_first"] for x in dd),
              "both": sum(x["pass_first_to_last"] and x["pass_last_to_first"] for x in dd)}
    print(g, per[g])
rng = np.random.default_rng(15122026); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; pl = []; plg = {g: [] for g in per}
for i in range(N):
    R = ret.copy()
    for bname in a7.BOOKS:                      # results shuffled among the same book's trades: readings keep their places, luck is dealt afresh
        ix = np.where(book == bname)[0]; R[ix] = R[rng.permutation(ix)]
    pl.append(one(R)[:3])
pl = np.array(pl)
res = {"trades": len(rows), "lost": int((ret <= 0).sum()), "lines_tried": len(lines), "readings": len(allk),
       "real": {"first_to_last": f, "last_to_first": r, "both": b}, "per_book": per,
       "placebo": {"shuffles": N, "both_mean": float(pl[:, 2].mean()), "both_median": float(np.median(pl[:, 2])), "both_p5": float(np.percentile(pl[:, 2], 5)),
                   "both_p95": float(np.percentile(pl[:, 2], 95)), "both_max": int(pl[:, 2].max()), "share_of_shuffles_with_at_least_real": float((pl[:, 2] >= b).mean()),
                   "first_to_last_mean": float(pl[:, 0].mean()), "last_to_first_mean": float(pl[:, 1].mean())},
       "passed_both": [x for x in detail if x["pass_first_to_last"] and x["pass_last_to_first"]], "all_lines": detail}
print(json.dumps(res["placebo"]))
for x in res["passed_both"]:
    print(x["book"], x["reading"], x["refuse"], "cutA %.4g" % x["cut_from_first"], x["seen_on_last"], "cutB %.4g" % x["cut_from_last"], x["seen_on_first"])
json.dump(res, open(os.path.join(a7.HERE, "scan.json"), "w"), indent=1)
