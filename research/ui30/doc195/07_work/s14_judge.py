"""Reads the rows of s13_claim.py and applies the design written there. Nothing is chosen here."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json
import numpy as np
from collections import defaultdict
R = [json.loads(l) for p in sorted(glob.glob("s13_rows_*.jsonl")) for l in open(p)]
days = sorted({r[0] for r in R}); FIRST = [d for d in days if d <= "2026-10-27"]; LATER = [d for d in days if d > "2026-10-27"]
EXP = {r[0] for r in R if r[1]}
rng = np.random.default_rng(195)
def boot(x):
    x = np.asarray(x, float); b = x[rng.integers(0, len(x), (5000, len(x)))].mean(1); return np.quantile(b, [.025, .975])
rnd = [r for r in R if r[2] == "rnd"]
rr5 = np.array([np.nan if r[9] is None else r[9] for r in rnd], float); rlo = np.array([r[12] for r in rnd], float); rhi = np.array([r[13] for r in rnd], float)
def val(r, src, h): return r[src][h]
def line(name, ds, side, nm, src=10, h=3):
    ds = set(ds); ev = [r for r in R if r[2] == side and r[3] == nm and r[0] in ds and val(r, src, h) is not None]
    if not ev: print(f"{name:26s} {side:4s} {nm}  no events"); return
    D = defaultdict(list); [D[r[0]].append(val(r, src, h)) for r in ev]
    Q = defaultdict(list); [Q[r[0]].append(val(r, src, h)) for r in rnd if r[0] in D and val(r, src, h) is not None]
    dm = {d: np.mean(v) for d, v in D.items()}; q = {d: np.mean(v) for d, v in Q.items()}
    x = np.array([dm[d] for d in dm]); y = np.array([q[d] for d in dm]); lo, hi = boot(x); l2, h2 = boot(x - y)
    down = int((x < 0).sum())
    allv = np.array([v for u in D.values() for v in u])
    print(f"{name:26s} {side:4s} {nm}  events {len(ev):5d} on {len(x):2d} days | mean of days {x.mean():+6.2f} % [{lo:+.2f}, {hi:+.2f}] | fell on {down:2d} of {len(x):2d} days | all events mean {allv.mean():+.2f}, middle {np.median(allv):+.2f}, fell {100 * (allv < 0).mean():.0f} % | random same days {y.mean():+.2f} | difference {np.mean(x - y):+.2f} [{l2:+.2f}, {h2:+.2f}]")
def matched(name, ds, side, nm, src=10, h=3):
    ds = set(ds); far = rlo > 2 if side == "low" else rhi > 2
    vals = np.array([np.nan if val(r, src, h) is None else val(r, src, h) for r in rnd], float)
    pool = far & np.isfinite(rr5) & np.isfinite(vals) & np.array([r[0] in ds for r in rnd]); D = defaultdict(list); n = 0
    for r in R:
        if r[2] != side or r[3] != nm or r[0] not in ds or val(r, src, h) is None or r[9] is None: continue
        ix = np.flatnonzero(pool & (abs(rr5 - r[9]) <= 1))
        if len(ix) < 5: continue
        if len(ix) > 20: ix = rng.choice(ix, 20, replace=False)
        D[r[0]].append(val(r, src, h) - vals[ix].mean()); n += 1
    if not D: print(name, side, nm, "no match"); return
    x = np.array([np.mean(v) for v in D.values()]); lo, hi = boot(x)
    print(f"{name:26s} {side:4s} {nm}  matched on the last 5 minutes' move, away from the extreme: {n} events, difference {x.mean():+.2f} % [{lo:+.2f}, {hi:+.2f}] on {len(x)} days")
print("days", len(days), "| first six", FIRST, "| expiry days", len(EXP), "| random moments", len(rnd))
for side, nm in (("low", "A"), ("low", "B"), ("high", "A"), ("high", "B")):
    print()
    line("the six days of the claim", FIRST, side, nm); line("the 40 days since", LATER, side, nm); line("all days", days, side, nm)
    line("  expiry days, all", [d for d in days if d in EXP], side, nm); line("  other days, all", [d for d in days if d not in EXP], side, nm)
    line("  since, middle of bid/ask", LATER, side, nm, src=11)
    for h, s in ((0, 60), (1, 180), (2, 300)): line(f"  since, after {s} s (extra)", LATER, side, nm, h=h)
    matched("  since", LATER, side, nm); matched("  since, bid/ask middle", LATER, side, nm, src=11)
