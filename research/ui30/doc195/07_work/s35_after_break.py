"""WHAT HAPPENS AFTER A BREAK, on every recorded day, and is it any different from an ordinary price?
DESIGN, written before any outcome was seen (25 Dec 2026, 14:05):
  breaks    every record of strikes_<day>.jsonl (28 Oct to 24 Dec) that is a real break by the class's own words: "OR" before 09:30
            left out, one for each second, contract, side and price; nearest expiry (archive with every strike, one price a second,
            itm5dec/out); not after 15:24; one contract and side counts once in 60 s, so a move through a cluster of levels is one
  outcome   "came back" = within 300 s the last price touches the level again or passes it. A silence over 60 s before the answer: dropped
  distance  how far beyond the level the break's own print already was (x %); coming back means giving that back
  control 1 the same contract and day, a random second 09:30-15:24, a made-up level the same x % behind the price: did the price touch it?
  control 2 the same, but of 200 random seconds the one whose last 60 s moved most like the 60 s before the break (same side)
  unit      the DAY: share of a day's breaks, then the mean of the days; range = 95 % of 10,000 resamples of whole days. Seed 195
  settings tried: 1 horizon, 2 controls. By name of the level: description only. argv: first and last file number, or "sum"."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json, sys
import numpy as np
from collections import defaultdict
O = "D:/ApexOptions/research/itm5dec/out/"; P = "D:/ApexOptions/data/paper/"; H = 300
def back(f, age, s, lv, up):
    """1 came back, 0 stayed, None not seen. f = last print carried forward, age = seconds since it."""
    w = f[s + 1:s + H + 1]; a = age[s + 1:s + H + 1]
    if len(w) < H: return None, None
    hit = np.flatnonzero(w <= lv + 1e-9 if up else w >= lv - 1e-9); gap = np.flatnonzero(a > 60)
    h = hit[0] if len(hit) else 10 ** 9; g = gap[0] if len(gap) else 10 ** 9
    if g < h: return None, None
    return (1, int(h) + 1) if h < 10 ** 9 else (0, None)
if sys.argv[1] != "sum":
    fs = sorted(glob.glob(P + "strikes_20??-??-??.jsonl")); a, b = int(sys.argv[1]), int(sys.argv[2])
    with open(f"s35_rows_{a:02d}.jsonl", "w") as out:
        for p in fs[a:b]:
            d = os.path.basename(p)[8:18]; z = np.load(O + f"opt_{d}.npz"); K = z["K"].astype(float).tolist(); L = z["ltp"].astype(np.float64); t0 = float(z["t_open"]); exp = str(z["expiry"]); n = len(L)
            rng = np.random.default_rng([195, int(d.replace("-", ""))]); C = {}; seen = set(); last = {}; k = 0
            for l in open(p, encoding="utf-8"):
                e = json.loads(l); q = e["key"].split("|"); s = int(round(e["t"] - t0))
                if q[2] != exp or float(q[3]) not in K or s > 369 * 60 or s < 60 or (e["label"].startswith("OR") and e["time"] < "09:30:00"): continue
                u = (s, e["key"], e["dir"], e["level"])
                if u in seen: continue
                seen.add(u); m = (e["key"], e["dir"])
                if s - last.get(m, -999) < 60: continue
                last[m] = s; c = (K.index(float(q[3])), 0 if q[4] == "CE" else 1)
                if c not in C:
                    x = L[:, c[0], c[1]]; ix = np.maximum.accumulate(np.where(np.isfinite(x), np.arange(n), -1)); f = np.where(ix >= 0, x[ix], np.nan); C[c] = (f, np.where(ix >= 0, np.arange(n) - ix, 9999))
                f, age = C[c]; up = e["dir"] == "UP"; r = e["px"] / e["level"]
                res, sec = back(f, age, s, e["level"], up)
                if res is None: continue
                mv = f[s] / f[s - 60] - 1; S = rng.integers(900, 369 * 60, 200); S = S[(age[S] <= 5) & np.isfinite(f[S - 60])]
                if len(S) < 20: continue
                c1 = back(f, age, int(S[0]), f[S[0]] / r, up)[0]; j = int(S[np.argmin(abs(f[S] / f[S - 60] - 1 - mv))]); c2 = back(f, age, j, f[j] / r, up)[0]
                out.write(json.dumps([d, e["label"], e["dir"], s, round(abs(100 * (r - 1)), 2), res, sec, c1, c2]) + "\n"); k += 1
            print(d, k, flush=True)
else:
    R = [json.loads(l) for p in sorted(glob.glob("s35_rows_*.jsonl")) for l in open(p)]; rng = np.random.default_rng(195)
    def boot(x): x = np.asarray(x, float); b = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return 100 * np.quantile(b, [.025, .975])
    def line(nm, F):
        D = defaultdict(list); [D[r[0]].append(r) for r in R if F(r) and r[7] is not None and r[8] is not None]
        a, c1, c2 = (np.array([np.mean([r[i] for r in v]) for v in D.values()]) for i in (5, 7, 8)); s = [r[6] for v in D.values() for r in v if r[5]]
        l1, h1 = boot(a - c1); l2, h2 = boot(a - c2); lo, hi = boot(a)
        print(f"{nm:22s} {sum(map(len, D.values())):6d} breaks on {len(D)} days | came back {100 * a.mean():.1f} % [{lo:.1f}, {hi:.1f}], half of those within {int(np.median(s))} s | ordinary price, same distance {100 * c1.mean():.1f} (difference {100 * (a - c1).mean():+.1f} [{l1:+.1f}, {h1:+.1f}]) | same move before it {100 * c2.mean():.1f} (difference {100 * (a - c2).mean():+.1f} [{l2:+.1f}, {h2:+.1f}])")
    line("all", lambda r: True)
    for lab in ("swing high", "swing low", "day high", "day low", "OR high", "OR low", "prior high", "prior low", "prior close"): line(lab, lambda r: r[1] == lab)
    x = np.array([r[4] for r in R]); print("already beyond the level at the break's own print: middle %.2f %%, 90 in 100 under %.2f %%" % (np.median(x), np.quantile(x, .9)))
