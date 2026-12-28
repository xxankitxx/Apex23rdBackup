"""The figures the corrected description quotes, from the rows of s13 (my own breaks) and s25 (the engine's own records)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json
import numpy as np
from collections import defaultdict
rng = np.random.default_rng(195)
R = [json.loads(l) for p in sorted(glob.glob("s13_rows_*.jsonl")) for l in open(p)]
E = [json.loads(l) for p in sorted(glob.glob("s25_rows_*.jsonl")) for l in open(p)]
rnd = [r for r in R if r[2] == "rnd"]
rday = defaultdict(list); [rday[r[0]].append(r[10][3]) for r in rnd if r[10][3] is not None]
rmean = {d: float(np.mean(v)) for d, v in rday.items()}
def boot(x, n=10000):
    x = np.asarray(x, float); b = x[rng.integers(0, len(x), (n, len(x)))].mean(1); return np.quantile(b, [.025, .975])
def show(name, D):
    ds = sorted(D); x = np.array([np.mean(D[d]) for d in ds]); q = np.array([rmean[d] for d in ds]); lo, hi = boot(x); l2, h2 = boot(x - q)
    print(f"{name:52s} {sum(map(len, D.values())):5d} breaks, {len(ds)} days: {x.mean():+.2f} % [{lo:+.2f}, {hi:+.2f}], fell on {(x < 0).sum()} | random moment {q.mean():+.2f} | difference {(x - q).mean():+.2f} [{l2:+.2f}, {h2:+.2f}], standard error {(x - q).std(ddof=1) / len(x) ** .5:.2f}")
for side in ("low", "high"):
    print("==", "day", side)
    for nm, w in (("B", "first time 1 % beyond, jump or slide"), ("A", "only a jump inside one second, as shipped")):
        for lab, f in (("19-27 Oct", lambda d: d <= "2026-10-27"), ("28 Oct on", lambda d: d > "2026-10-27")):
            D = defaultdict(list); [D[r[0]].append(r[10][3]) for r in R if r[2] == side and r[3] == nm and f(r[0]) and r[10][3] is not None]; show(f"{lab}, {w}", D)
    D = defaultdict(list); [D[r[0]].append(r[6]) for r in E if r[2] == side]; show("28 Oct on, the engine's OWN records", D)
# the group that fell as fast in the last five minutes but was nowhere near its low: what did IT do next?
rr5 = np.array([np.nan if r[9] is None else r[9] for r in rnd], float); rlo = np.array([r[12] for r in rnd], float); rhi = np.array([r[13] for r in rnd], float)
val = np.array([np.nan if r[10][3] is None else r[10][3] for r in rnd], float); late = np.array([r[0] > "2026-10-27" for r in rnd])
for side, far in (("low", rlo > 2), ("high", rhi > 2)):
    pool = far & late & np.isfinite(rr5) & np.isfinite(val); D, M = defaultdict(list), defaultdict(list)
    for r in R:
        if r[2] != side or r[3] != "B" or r[0] <= "2026-10-27" or r[10][3] is None or r[9] is None: continue
        ix = np.flatnonzero(pool & (abs(rr5 - r[9]) <= 1))
        if len(ix) < 5: continue
        D[r[0]].append(r[10][3]); M[r[0]].append(float(val[ix].mean()))
    x = np.array([np.mean(D[d]) for d in D]); y = np.array([np.mean(M[d]) for d in D]); lo, hi = boot(x - y)
    print(f"day {side}, same fall or rise in the last 5 minutes but more than 2 % from the day's {side}: they moved {y.mean():+.2f} %, the breaks {x.mean():+.2f} %, difference {(x - y).mean():+.2f} [{lo:+.2f}, {hi:+.2f}] on {len(D)} days")
