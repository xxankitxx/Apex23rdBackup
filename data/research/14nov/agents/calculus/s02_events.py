"""calculus 02: an UNDERLYING-only event study of the kinematic states (no option pricing), so the families can be
judged on far more data than the option arena allows:
  A  the found split (7 May - 16 Oct 2026), per-second future, decisions at each minute's last second
  B  two years of 1-minute futures BEFORE the holdout year (15 Nov 2022 - 13 Nov 2024; h4.pkl, read-only), never
     touching the holdout, judged or window dates.
Features at decision minute m (rows <= decision only): velocity v_W and curvature a_W of a one-sided quadratic fit over
W = 5/10/20/40 min (in sigmas of the W-move), displacement d_L over 10/20/30/60 min (day sigmas), energy ratio ke_W,
distance from a 30-min EMA, the day-so-far quadratic (projectile) fit. Targets: the forward move over 15/30/60 min in
day sigmas. Writes events_A.parquet and events_B.parquet in this folder."""
import os, sys, pickle
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from apex import fastlab as FL
import calc

HERE = os.path.dirname(os.path.abspath(__file__))
WS = (5, 10, 20, 40)
LS = (10, 20, 30, 60)
HS = (15, 30, 60)


def minute_feats(c, em, mins, sec):
    """c: price series sampled every `sec` seconds (1 for per-second, 60 for minute bars). mins: decision indices into
    the minute grid (decision = end of minute m). Returns a dict of arrays over mins."""
    x, first = calc.clean(c)
    step = 60 // sec if sec < 60 else 1
    idx = np.array([(m * 60 + 59) // sec if sec < 60 else m for m in mins])
    out = {}
    for W in WS:
        Wn = W * 60 // sec
        P = calc.kernels(Wn, 2)
        e = em * np.sqrt(W * 60 / calc.DAY_S)
        c1 = calc.cfilt(x, P[1], first); c2 = calc.cfilt(x, P[2], first)
        out[f"v{W}"] = c1[idx] / e
        out[f"a{W}"] = c2[idx] / e
        r = FL.lagdiff(x, max(1, 60 // sec))                              # 1-minute returns
        rv = FL.roll_sum(np.where(np.isfinite(r), r * r, 0.0), Wn) / max(1, 60 // sec)
        out[f"ke{W}"] = (c1[idx] ** 2) / np.where(rv[idx] > 0, rv[idx], np.nan)
    for L in LS:
        Ln = L * 60 // sec
        d = FL.lagdiff(x, Ln)
        out[f"d{L}"] = d[idx] / em
    for tm in (10, 30, 60, 120):
        eq = FL.ema(x, tm * 60.0 / sec)
        out[f"x{tm}"] = (x[idx] - eq[idx]) / em
    r1 = FL.lagdiff(x, max(1, 60 // sec))
    for tm in (30, 60):
        rvl = FL.roll_sum(np.where(np.isfinite(r1), r1 * r1, 0.0), tm * 60 // sec) / max(1, 60 // sec)
        eq = FL.ema(x, tm * 60.0 / sec)
        out[f"xr{tm}"] = (x[idx] - eq[idx]) / np.sqrt(np.where(rvl[idx] > 0, rvl[idx], np.nan))
    # projectile: quadratic over the whole day so far (u = t / elapsed), at the newest point
    pv = np.full(len(mins), np.nan); pa = np.full(len(mins), np.nan)
    for n, j in enumerate(idx):
        if j < 600 // sec + 1:
            continue
        ys = x[: j + 1: max(1, 60 // sec)]
        u = (np.arange(len(ys)) - (len(ys) - 1)) / max(1, len(ys) - 1)
        A = np.vander(u, 3, increasing=True)
        cf = np.linalg.lstsq(A, ys, rcond=None)[0]
        pv[n] = cf[1] / em; pa[n] = cf[2] / em
    out["pv"] = pv; out["pa"] = pa
    out["dopen"] = (x[idx] - x[0]) / em
    for H in HS:
        Hn = H * 60 // sec
        j2 = np.minimum(idx + Hn, len(x) - 1)
        f = (x[j2] - x[idx]) / em
        f[idx + Hn > len(x) - 1] = np.nan
        out[f"y{H}"] = f
        # path extremes over the next H (for an option-like view)
        mx = np.array([np.nanmax(x[j + 1: j + Hn + 1]) if j + Hn < len(x) else np.nan for j in idx])
        mn = np.array([np.nanmin(x[j + 1: j + Hn + 1]) if j + Hn < len(x) else np.nan for j in idx])
        out[f"up{H}"] = (mx - x[idx]) / em; out[f"dn{H}"] = (x[idx] - mn) / em
    out["m"] = np.array(mins)
    return out


def part_A():
    import arena, lab1s
    rows = []
    for d in arena.sessions("found"):
        m = lab1s.meta().get(d)
        if m is None:
            continue
        D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
        if D is None:
            continue
        em = m.get("em")
        if not em:
            continue
        o = minute_feats(D["fs"], float(em), list(range(10, 340)), 1)
        o = pd.DataFrame(o); o["day"] = d; o["dte"] = int(D["dte"]); o["src"] = "A"
        rows.append(o)
    E = pd.concat(rows, ignore_index=True)
    E.to_parquet(os.path.join(HERE, "events_A.parquet"))
    print("A", E.day.nunique(), len(E))


def part_B():
    A = pickle.load(open(r"D:\ApexOptions\data\research\14nov\work\h1\h4.pkl", "rb"))
    rows = []
    for d in A:
        if d["day"] >= "2024-11-14" or not d.get("em"):
            continue
        c = np.asarray(d["c"], float) - d["basis"]
        o = minute_feats(c, float(d["em"]), list(range(10, 340)), 60)
        o = pd.DataFrame(o); o["day"] = d["day"]; o["dte"] = int(d["dte"]); o["src"] = "B"
        rows.append(o)
    E = pd.concat(rows, ignore_index=True)
    E.to_parquet(os.path.join(HERE, "events_B.parquet"))
    print("B", E.day.nunique(), len(E))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "AB"
    if "B" in which:
        part_B()
    if "A" in which:
        part_A()
