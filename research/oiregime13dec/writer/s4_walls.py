"""13 Dec, writer angle, section 4b: defence against capitulation at big strikes. Reads events.parquet (s4_events.py).

    py -3.13 research/oiregime13dec/writer/s4_walls.py disc|held     -> out_s4_<which>.txt
Frozen before any outcome was looked at:
  WALL      = the approached strike ranks 1-3 in its side's open interest beyond the forward
  DEFENCE   = that OI rose more than +2 % over the 15 minutes round the touch;  CAPITULATION = fell more than 2 %;  else FLAT
  Placebo   = the same event at strikes that are NOT walls (rank 4 or worse), split by round-100 or not
  Dose      = terciles of rupees written among defence events (cut points from discovery days)
Outcomes: smove_h (points THROUGH the strike, + = break direction), BREAK / REJECT / STALL in 60 minutes, range_30.
One specification was run; nothing was tuned on outcomes.
"""
import sys
import numpy as np, pandas as pd
from common import *
which = sys.argv[1] if len(sys.argv) > 1 else "disc"
ev = pd.read_parquet(os.path.join(HERE, "events.parquet"))
ev["cls"] = np.where(ev.doi_rel > 0.02, "defence", np.where(ev.doi_rel < -0.02, "capitulation", "flat"))
ev["wall"] = ev["rank"] <= 3
dq = ev[ev.disc & (ev.cls == "defence")].rupees.quantile([1 / 3, 2 / 3]).values
ev["is_reject"] = np.where(ev.full60, (ev.result == "reject").astype(float), np.nan)
ev["is_break"] = np.where(ev.full60, (ev.result == "break").astype(float), np.nan)
x = split(ev, which).copy()
out = open(os.path.join(HERE, f"out_s4_{which}.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)

def line(tag, e):
    if len(e) == 0:
        P(f"  {tag:44s} no events"); return
    f = e[e.full60]
    br, rj = (f.result == "break").mean() * 100 if len(f) else np.nan, (f.result == "reject").mean() * 100 if len(f) else np.nan
    s = f"  {tag:44s} ev {len(e):3d} days {e.day.nunique():2d} | break {br:4.0f}% reject {rj:4.0f}% stall {100 - br - rj:4.0f}% (n {len(f)}) |"
    for h in (5, 15, 30, 60):
        d = day_stat(e.groupby("day")[f"smove_{h}"].mean())
        s += f" h{h}: {d['mean']:+6.1f} [{d['lo']:+6.1f},{d['hi']:+6.1f}] {d['pos']}/{d['n']} |"
    P(s + f" rng30 {e.range_30.median():5.1f}")

def diff(tag, a, b, col="smove_30"):
    """pooled mean difference a - b with a bootstrap over days (both groups resampled by day together)"""
    dd = sorted(set(a.day) | set(b.day)); rng = np.random.default_rng(11)
    ga, gb = {d: g[col].dropna().values for d, g in a.groupby("day")}, {d: g[col].dropna().values for d, g in b.groupby("day")}
    def one(ds):
        va = np.concatenate([ga.get(d, np.empty(0)) for d in ds]); vb = np.concatenate([gb.get(d, np.empty(0)) for d in ds])
        return va.mean() - vb.mean() if len(va) and len(vb) else np.nan
    bs = np.array([one(rng.choice(dd, len(dd))) for _ in range(2000)])
    P(f"  DIFF {tag:38s} {col}: {one(dd):+6.2f}  90% [{np.nanquantile(bs, .05):+6.2f}, {np.nanquantile(bs, .95):+6.2f}]  P(diff>0) {np.nanmean(bs > 0):.2f}")

P(f"#### {which}: {len(x)} events on {x.day.nunique()} days.  smove_h in index points, mean of day means, 90% day-bootstrap, days>0/n")
P(f"defence rupee terciles (discovery): {dq[0] / 1e7:.2f} and {dq[1] / 1e7:.2f} crore of premium")
for lab, e0 in (("NORMAL DAYS", x[~x.expiry_day]), ("EXPIRY DAYS", x[x.expiry_day]), ("ALL DAYS", x)):
    P(f"\n=== {lab} ===")
    P("-- A. is a wall different from any strike? (round-number placebo)")
    line("wall (rank 1-3), all", e0[e0.wall])
    line("  the wall itself (rank 1)", e0[e0["rank"] == 1])
    line("  wall on a 500 multiple", e0[e0.wall & e0.r500])
    line("not a wall (rank 4+), round 100", e0[~e0.wall & e0.r100])
    line("not a wall (rank 4+), 50s only", e0[~e0.wall & ~e0.r100])
    line("not a wall (rank 6+), any", e0[e0["rank"] >= 6])
    for c in ("smove_15", "smove_30", "smove_60", "range_30", "is_reject", "is_break"):
        diff("wall - nonwall round100", e0[e0.wall], e0[~e0.wall & e0.r100], c)
    diff("wall - nonwall any", e0[e0.wall], e0[~e0.wall], "smove_30")
    P("-- B. defence against capitulation AT WALLS")
    for c in ("defence", "flat", "capitulation"):
        line(f"wall, {c}", e0[e0.wall & (e0.cls == c)])
    for c in ("smove_5", "smove_15", "smove_30", "smove_60", "range_30", "is_reject", "is_break"):
        diff("wall defence - wall capitulation", e0[e0.wall & (e0.cls == "defence")], e0[e0.wall & (e0.cls == "capitulation")], c)
    P("-- C. the same split at strikes that are NOT walls (placebo for B)")
    for c in ("defence", "flat", "capitulation"):
        line(f"non-wall, {c}", e0[~e0.wall & (e0.cls == c)])
    diff("nonwall defence - capitulation", e0[~e0.wall & (e0.cls == "defence")], e0[~e0.wall & (e0.cls == "capitulation")], "smove_30")
    P("-- D. dose: rupees of premium written in the 15 minutes (defence events, all strikes; then walls)")
    de = e0[e0.cls == "defence"]
    for nm, sel in (("low  third", de.rupees <= dq[0]), ("mid  third", (de.rupees > dq[0]) & (de.rupees <= dq[1])), ("high third", de.rupees > dq[1])):
        line(f"defence {nm} (med {de.rupees[sel].median() / 1e7:5.2f} cr)", de[sel])
    line("wall defence, high third", de[de.wall & (de.rupees > dq[1])])
    diff("defence high - low third", de[de.rupees > dq[1]], de[de.rupees <= dq[0]], "smove_30")
    P("-- E. calls (forward coming up) and puts (coming down) apart, walls only")
    for sd in ("c", "p"):
        for c in ("defence", "capitulation"):
            line(f"side {sd} wall {c}", e0[e0.wall & (e0.side == sd) & (e0.cls == c)])
    P("-- F. pre-touch speed (points gained toward the strike in the 15 minutes before the touch), by class, walls")
    P("   " + e0[e0.wall].groupby("cls").pre15.agg(["count", "median", "mean"]).round(1).to_string().replace("\n", "\n   "))
out.close()
