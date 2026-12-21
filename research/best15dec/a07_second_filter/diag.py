"""Stage 1b: why real lines pass less often than shuffled ones; other settings of the scan; a second placebo (shuffle inside each half)."""
import a7, json, os, sys, collections
import numpy as np
rows = json.load(open(os.path.join(a7.HERE, "rows.json")))
allk = sorted({k for r in rows for k in r["r"]})
ret = np.array([r["ret"] for r in rows]); first = np.array([r["first"] for r in rows]); book = np.array([r["book"] for r in rows])


def build(min_n=10):
    L = []
    for g in a7.BOOKS + ["all"]:
        gm = np.ones(len(rows), bool) if g == "all" else book == g
        for k in allk:
            v = np.array([r["r"].get(k, np.nan) for r in rows]); ok = gm & np.isfinite(v)
            ia, ib = np.where(ok & first)[0], np.where(ok & ~first)[0]
            if len(ia) < min_n or len(ib) < min_n or len(np.unique(v[ok])) < 2:
                continue
            for low in (True, False):
                L.append((g, k, low, v, ia, ib))
    return L


def pick(v, idx, low, R, min_ref, max_frac):
    o = idx[np.argsort(v[idx] if low else -v[idx], kind="stable")]; vv = v[o]; rr = R[o]
    cg = np.cumsum(np.log1p(rr / 100.0)); big = np.cumsum(rr >= 20.0); n = np.arange(1, len(o) + 1)
    okc = (n >= min_ref) & (n <= max_frac * len(o)) & (big == 0) & (cg < 0)
    okc[:-1] &= vv[:-1] != vv[1:]; okc[-1] = False
    if not okc.any():
        return None
    j = int(np.argmin(np.where(okc, cg, np.inf)))
    return 0.5 * (vv[j] + vv[j + 1])


def why(v, idx, low, thr, R):
    m = (v[idx] < thr) if low else (v[idx] > thr); rr = R[idx][m]
    if m.sum() < 2: return "fewer than 2 refused"
    if (rr >= 20).any(): return "refused a win of 20 %+"
    if (rr <= 0).sum() <= (rr > 0).sum(): return "not more losers than winners"
    if np.log1p(rr / 100.0).sum() >= 0: return "refused trades made money"
    return "pass"


def one(L, R, min_ref, max_frac):
    c = collections.Counter(); both = 0
    for g, k, low, v, ia, ib in L:
        ta, tb = pick(v, ia, low, R, min_ref, max_frac), pick(v, ib, low, R, min_ref, max_frac)
        wa = why(v, ib, low, ta, R) if ta is not None else "no cut found"; wb = why(v, ia, low, tb, R) if tb is not None else "no cut found"
        c[wa] += 1; c[wb] += 1; both += wa == "pass" and wb == "pass"
    return both, c


def shuffled(rng, inside_half):
    R = ret.copy()
    for b in a7.BOOKS:
        for hm in ((first, ~first) if inside_half else (np.ones(len(ret), bool),)):
            ix = np.where((book == b) & hm)[0]; R[ix] = R[rng.permutation(ix)]
    return R


P = os.path.join(a7.HERE, "scan_settings.json"); out = json.load(open(P)) if os.path.exists(P) else []; N = int(sys.argv[1]); SEL = [int(x) for x in sys.argv[2].split(",")]
ALLS = ((3, 0.5, False), (3, 0.5, True), (2, 0.5, False), (5, 0.5, False), (3, 0.3, False), (5, 0.3, True))
for min_ref, max_frac, inside in [ALLS[i] for i in SEL]:
    L = build(); rng = np.random.default_rng(7)
    b, c = one(L, ret, min_ref, max_frac); pb = []; pc = collections.Counter()
    for i in range(N):
        x, y = one(L, shuffled(rng, inside), min_ref, max_frac); pb.append(x); pc.update(y)
    o = {"least_refused": min_ref, "most_refused_share": max_frac, "placebo": "results shuffled within book inside each half" if inside else "results shuffled within book over 36 days",
         "lines": len(L), "real_pass_both": b, "placebo_mean": float(np.mean(pb)), "placebo_p5": float(np.percentile(pb, 5)), "placebo_p95": float(np.percentile(pb, 95)),
         "share_of_shuffles_at_or_above_real": float(np.mean(np.array(pb) >= b)), "share_of_shuffles_at_or_below_real": float(np.mean(np.array(pb) <= b)),
         "real_reasons_of_2x_lines": dict(c), "placebo_reasons_mean": {k: round(v / N, 1) for k, v in pc.items()}}
    out.append(o); print(json.dumps(o))
json.dump(out, open(P, "w"), indent=1)
