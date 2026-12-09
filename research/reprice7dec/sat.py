"""7 Dec, owner: "you assumed that if the market just sat there it does not count. Actually that is what will turn out
more profitable." Test: the same held-up rule, but for a market that SAT: the index never went 12 points from the
level in between. Reference = the oldest minute (5 to 60 back) within 5 points of now with the whole stretch in between
inside 12 points (the longest sit). Held: same bar as the panel (extra >= max(1.5, 1.5 %), dearer in plain terms,
extra >= 2 x spread). Episodes, entry and outcome exactly as study.py. Compared with the went-away events
(findings.parquet) and the no-reason trades. In-sample, 33 tapes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load, OUT, NB
from apex import fastlab as FL
from apex.engine import revisit as RV
from study import label, episodes
sit_ref = RV.sit            # the live detector uses the same function
rows = []
for day in FL.days():
    L = load(day)
    if L is None: continue
    D, spot, bid, ask, (S, F, T, ce, pe, cs, ps) = L; K = D["K"]
    for m in range(RV.GAP_MIN, NB - 3):
        r = sit_ref(S, m)
        if r is None: continue
        m0, mx = r; up, dn = RV.watch(K, S[m])
        for call, js in ((True, up), (False, dn)):
            p, q, sp = (ce, pe, cs) if call else (pe, ce, ps)
            for rank, j in enumerate(js):
                c = RV.compare(m, m0, S, F, T, float(K[j]), p[:, j], call)
                if c is None: continue
                o = RV.compare(m, m0, S, F, T, float(K[j]), q[:, j], not call)
                spread = float(sp[m, j]) if np.isfinite(sp[m, j]) else 0.0
                bar = max(RV.MIN_EXTRA, RV.PCT_EXTRA * c["p1"])
                held = bool(c["extra"] >= bar and c["raw"] >= 0 and c["extra"] >= 2 * spread)
                if not held: continue
                lb = label(bid, ask, j, 0 if call else 1, m * 60 + 59)
                if lb:
                    rows.append(dict(c, day=day, m=m, side="CE" if call else "PE", strike=float(K[j]), gap=m - m0, rng=mx, held=True,
                                     other=o["extra"] if o else np.nan, dte0=bool(D["dte0"]), **lb))
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "sat.parquet"))
F0 = pd.read_parquet(os.path.join(OUT, "findings.parquet")); v, b = F0[F0.src == "visit"], F0[F0.src == "base"]
days = sorted(F0.day.unique()); half = days[len(days) // 2]
def line(f):
    if not len(f): return "n=   0"
    a, c = f[f.day < half], f[f.day >= half]
    return (f"n={len(f):4d}  lost {100*(f.w10==0).mean():5.1f}%  won {100*(f.w10==1).mean():5.1f}%  30-min {f.ret30.mean():+6.1f}%  best {f.mfe.median():+5.1f}%"
            f"  | halves won {100*(a.w10==1).mean():3.0f}% of {len(a)} / {100*(c.w10==1).mean():3.0f}% of {len(c)}")
Ls = []
for side, nm in (("CE", "calls"), ("PE", "puts")):
    for dn, sel in (("all days", None), ("non-expiry days", False)):
        f = lambda X: X if sel is None else X[X.dte0 == sel]
        rs, vs, bs = f(R[R.side == side]), f(v[v.side == side]), f(b[b.side == side])
        e = episodes(rs, rs.held)
        Ls.append(f"\n===== {nm}, {dn} =====")
        Ls.append("  no reason, every 10th minute            " + line(bs))
        Ls.append("  went away 12+ and came back (panel now) " + line(episodes(vs, vs.held)))
        Ls.append("  SAT within 12 points, premium grew      " + line(e))
        Ls.append("     sat 5 to 14 minutes                  " + line(e[e.gap < 15]))
        Ls.append("     sat 15 to 29 minutes                 " + line(e[(e.gap >= 15) & (e.gap < 30)]))
        Ls.append("     sat 30 to 60 minutes                 " + line(e[e.gap >= 30]))
        Ls.append("     stayed within 6 points              " + line(e[e.rng < 6]))
        Ls.append("     moved 6 to 12 points                 " + line(e[e.rng >= 6]))
        Ls.append("     forward and volatility both up 2+    " + line(episodes(rs, rs.held & (rs.vol >= 2) & (rs["basis"] >= 2))))
        Ls.append("     opposite option cheaper than fair    " + line(e[e.other < 0]))
        Ls.append("     opposite option dearer too           " + line(e[e.other >= 0]))
txt = "\n".join(Ls); open(os.path.join(OUT, "sat.txt"), "w", encoding="utf-8").write(txt); print(txt)

# the counted record beside a sat-still card (data/learning/premium_hold.json; study.py writes the file, this adds to it)
import json
from apex import config, fsutil
path = os.path.join(config.LEARN_DIR, "premium_hold.json")
try:
    rec = json.load(open(path, encoding="utf-8"))
except (OSError, ValueError):
    rec = {}
cell = lambda x: {"n": int(len(x)), "win": float((x.w10 == 1).mean()) if len(x) else None, "lose": float((x.w10 == 0).mean()) if len(x) else None}
rec["tight"] = RV.TIGHT
for side in ("CE", "PE"):
    rs = R[R.side == side]; e = episodes(rs, rs.held)
    rec.setdefault(side, {}).update(sat=cell(e), sat_tight=cell(e[e.rng < RV.TIGHT]))
with open(path + ".tmp", "w", encoding="utf-8") as f:
    json.dump(rec, f)
fsutil.replace(path + ".tmp", path)
