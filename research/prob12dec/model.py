"""12 Dec: replacements for the card's chances, each tested WALK-FORWARD: a day's trades are predicted from earlier days
only (first WARM days are warm-up). Compared on the Brier score (lower is better) with one flat number and with the
present card. Reads out/u.pkl (check.py)."""
import collections, os, pickle, sys, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
U = pickle.load(open(os.path.join(HERE, "out", "u.pkl"), "rb"))
for r in U: r["fam"] = "ts_c20_9y" if r["book"] in ("ts_c20_9y", "c20_9y") else r["book"]
days = sorted({r["day"] for r in U}); WARM = 8
FAMS = ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"); PRIOR = 20
def brier(p, y): return float(np.mean((np.asarray(p) - np.asarray(y, float)) ** 2))
def caltab(p, y, edges=(0, .2, .3, .4, .5, .6, .7, .8, 1.01)):
    p = np.asarray(p); y = np.asarray(y, float); out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p >= lo) & (p < hi)
        if m.sum(): out.append((lo, hi, int(m.sum()), 100 * p[m].mean(), 100 * y[m].mean()))
    return out
def show(lab, p, y):
    y = np.asarray(y, float)
    print(f"  {lab:44s} n {len(y):4d} Brier {brier(p, y):.4f}  said {100*np.mean(p):5.1f} happened {100*y.mean():5.1f}")
def wf(rows, target, predict):
    """predict(train_rows, test_rows) -> probabilities; walk forward by day"""
    P, Y, RR = [], [], []
    for i, d in enumerate(days):
        if i < WARM: continue
        te = [r for r in rows if r["day"] == d]
        if not te: continue
        tr = [r for r in rows if r["day"] < d]
        P += list(predict(tr, te)); Y += [r[target] for r in te]; RR += te
    return np.array(P), np.array(Y, float), RR
def flat(target): return lambda tr, te: [np.mean([r[target] for r in tr])] * len(te)
def bybook(target):
    def f(tr, te):
        allr = np.mean([r[target] for r in tr]); out = []
        for r in te:
            v = [x[target] for x in tr if x["fam"] == r["fam"]]
            out.append((sum(v) + PRIOR * allr) / (len(v) + PRIOR))          # the book's own record, pulled to the all-book rate while it is short
        return out
    return f
def feats(r, extra=()):
    x = [float(r["fam"] == f) for f in FAMS]
    for k, d in extra:
        v = r.get(k); x.append(d if v is None else float(v))
    return x
def logit(target, extra):
    def f(tr, te):
        X = np.array([feats(r, extra) for r in tr]); y = np.array([r[target] for r in tr], int)
        if y.min() == y.max(): return [y.mean()] * len(te)
        mu = X.mean(0); sd = X.std(0) + 1e-9
        m = LogisticRegression(C=0.3, max_iter=500).fit((X - mu) / sd, y)
        return m.predict_proba((np.array([feats(r, extra) for r in te]) - mu) / sd)[:, 1]
    return f
print(f"entries {len(U)}, days {len(days)}, first {WARM} days warm-up; every figure below is on days the method had not seen")
RES = {}
for target, cardk, nm in (("won", None, "ends in profit"), ("t10", "p10", "touches +10 % while held"), ("t20", "p20", "touches +20 % while held")):
    print(f"\n== AT ENTRY: {nm}")
    p0, y, rr = wf(U, target, flat(target)); show("one flat number", p0, y)
    pb, _, _ = wf(U, target, bybook(target)); show("the book's own counted record", pb, y)
    if cardk:
        m = np.array([r[cardk] is not None for r in rr])
        show("present card (where it gave a number)", np.array([r[cardk] or 0 for r in rr])[m] / 100, y[m]); show("  book record on those same trades", pb[m], y[m])
    for lab, ex in (("record + card reach chance", (("p20", 27.0),)), ("record + forecast pT", (("pT", 0.40),)), ("record + reach + pT + expiry day", (("p20", 27.0), ("pT", 0.40), ("expiry_day", 0.0))),
                    ("record + delta + volatility", (("delta", 0.55), ("iv", 14.0)))):
        pm, _, _ = wf(U, target, logit(target, ex)); show(lab, pm, y)
    RES[target] = (pb, y, rr)
    for lo, hi, n, s, h in caltab(pb, y): print(f"      book record said {100*lo:.0f}-{100*hi:.0f}: {n:3d} trades, said {s:4.1f}, happened {h:4.1f}")
# ---- in the trade
MARKS = (1, 2, 3, 5, 8, 12, 20, 30)
S = []
for r in U:
    g, n = r["g"], r["n"]
    for mk in MARKS:
        s = mk * 60
        if s >= n: break
        S.append(dict(day=r["day"], fam=r["fam"], kind=r["kind"], mk=mk, g=float(g[s]), pk=float(g[: s + 1].max()), lo=float(g[: s + 1].min()), won=r["won"], ret=r["ret"], t10=r["t10"]))
print(f"\n== IN THE TRADE: ends in profit, read at {MARKS} minutes ({len(S)} readings of {len(U)} trades)")
def sfe(r): return [float(r["fam"] == f) for f in FAMS] + [np.clip(r["g"], -20, 40), np.clip(r["pk"], 0, 40), np.clip(r["lo"], -20, 0), np.log(r["mk"]), np.clip(r["g"], -20, 40) * np.log(r["mk"])]
def live_logit(tr, te):
    X = np.array([sfe(r) for r in tr]); y = np.array([r["won"] for r in tr], int); mu = X.mean(0); sd = X.std(0) + 1e-9
    m = LogisticRegression(C=0.3, max_iter=800).fit((X - mu) / sd, y)
    return m.predict_proba((np.array([sfe(r) for r in te]) - mu) / sd)[:, 1]
GB = (-100, -8, -5, -3, -1, 1, 3, 5, 8, 12, 20, 1000)
def gb(g): return int(np.searchsorted(GB, g, side="right")) - 1
def live_table(tr, te):
    c = collections.defaultdict(lambda: [0, 0]); ca = collections.defaultdict(lambda: [0, 0]); base = np.mean([r["won"] for r in tr])
    for r in tr:
        for key, dd in (((r["fam"], r["mk"], gb(r["g"])), c), ((r["mk"], gb(r["g"])), ca)):
            dd[key][0] += 1; dd[key][1] += r["won"]
    out = []
    for r in te:
        n2, w2 = ca[(r["mk"], gb(r["g"]))]; pa = (w2 + 5 * base) / (n2 + 5)
        n1, w1 = c[(r["fam"], r["mk"], gb(r["g"]))]
        out.append((w1 + 10 * pa) / (n1 + 10))
    return out
pf, y, rr = wf(S, "won", flat("won")); show("one flat number", pf, y)
pbk, _, _ = wf(S, "won", bybook("won")); show("the book's entry record, never updated", pbk, y)
pt, _, _ = wf(S, "won", live_table); show("counted table (minutes x gain now x book)", pt, y)
pl, _, _ = wf(S, "won", live_logit); show("fitted curve (gain, peak, worst, minutes)", pl, y)
for nm, p in (("counted table", pt), ("fitted curve", pl)):
    print(f"    {nm}:")
    for lo, hi, n, s, h in caltab(p, y, (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.01)): print(f"      said {100*lo:3.0f}-{100*hi:3.0f}: {n:4d} readings, said {s:5.1f}, happened {h:5.1f}  ({h - s:+.1f})")
print("    by minute mark (fitted curve / counted table / flat):")
for mk in MARKS:
    m = np.array([r["mk"] == mk for r in rr]); print(f"      {mk:2d} min: n {m.sum():4d}  {brier(pl[m], y[m]):.4f} / {brier(pt[m], y[m]):.4f} / {brier(pf[m], y[m]):.4f}")
print("    by book and by kind of day (fitted curve vs flat):")
for f in FAMS:
    m = np.array([r["fam"] == f for r in rr]); print(f"      {f:11s} n {m.sum():4d}  {brier(pl[m], y[m]):.4f} vs {brier(pf[m], y[m]):.4f}   said {100*pl[m].mean():.1f} happened {100*y[m].mean():.1f}")
for k in ("replay", "live"):
    m = np.array([r["kind"] == k for r in rr]); print(f"      {k:11s} n {m.sum():4d}  {brier(pl[m], y[m]):.4f} vs {brier(pf[m], y[m]):.4f}   said {100*pl[m].mean():.1f} happened {100*y[m].mean():.1f}")
pickle.dump(dict(S=S, pl=pl, pt=pt, pf=pf, y=y, rr=rr, RES={k: (v[0], v[1]) for k, v in RES.items()}), open(os.path.join(HERE, "out", "model.pkl"), "wb"))
