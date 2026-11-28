"""micro_1s ev1 (FOUND ONLY): per-second velocity-burst events and their exact arena-priced option outcomes.
Event: the L-second move of fs crosses z0 day-sigmas scaled to L (ze_L = v_L / (em sqrt(L / 22500)) >= 1.2), first
crossing, 120-s refractory per (L, direction). For each event: features at i, forward fs moves (h s after the fill),
and the option result of the FADE side (and the FOLLOW side) under several exit ladders, priced by arena's own path."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena, mlib
N = mlib.N
LS = (30, 60, 120, 300)
Z0 = 1.2
LAD = {"def": None,
       "h120": dict(sl=0.10, trail=999.0, hold=120, floor=None, ptrail=False),
       "h300": dict(sl=0.10, trail=999.0, hold=300, floor=None, ptrail=False),
       "h600": dict(sl=0.12, trail=999.0, hold=600, floor=None, ptrail=False),
       "t15": dict(sl=0.10, trail=15.0, hold=900, floor="ramp", ptrail=False)}
FOLLOW_LAD = ("def", "h300")
KEEP = ["rvr", "rvr300", "jmp300", "vr30", "er1s300", "act60", "nh300", "nl300", "nh900", "nl900", "bars_up", "bars_dn", "m20", "m60",
        "pos20", "dayhi_age", "daylo_age", "from_hi", "from_lo", "zl60", "zl300", "ze60", "ze300", "acc60", "v15", "v30", "v60", "v120", "v300"]


def events(D, X, em):
    out = []
    for L in LS:
        z = X[f"ze{L}"] if f"ze{L}" in X else None
        if z is None:
            v = mlib.FL.lagdiff(D["fs"], L); z = v / (em * np.sqrt(L / 22500.0))
        for sg in (1, -1):
            m = np.nan_to_num(sg * z, nan=-9) >= Z0
            on = np.flatnonzero(m & ~np.r_[False, m[:-1]])
            last = -10 ** 9
            for i in on:
                if i - last < 120 or i < 300 or i > 345 * 60:
                    continue
                last = i
                # the peak z this crossing reaches is NOT known at i; only z at i is used
                out.append((int(i), L, sg, float(sg * z[i])))
    return out


def main():
    days = arena.sessions("found")
    rows = []; t0 = time.time()
    for k, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        D = ctx["D"]; em = ctx["meta"]["em"]
        if (D["dte0"] and not arena.has_wx(d)) or not em:
            continue
        X = mlib.micro_feats(D, em)
        X["ze30"] = mlib.FL.lagdiff(D["fs"], 30) / (em * np.sqrt(30 / 22500.0))
        X["ze120"] = mlib.FL.lagdiff(D["fs"], 120) / (em * np.sqrt(120 / 22500.0))
        Lb = mlib.Labeler(ctx)
        fs = D["fs"]
        for (i, L, sg, z) in events(D, X, em):
            r = dict(day=d, i=i, L=L, sg=sg, z=z, exp=int(bool(D["dte0"])), dte=D["dte"], em=em, iv=D["iv"])
            for f in KEEP:
                r[f] = float(X[f][i])
            for h in (30, 60, 120, 180, 300, 600, 900, 1800):
                j = min(i + 1 + h, N - 1)
                r[f"F{h}"] = float(-sg * (fs[j] - fs[i + 1]))          # in the FADE direction, points
            fade = "PE" if sg > 0 else "CE"; follow = "CE" if sg > 0 else "PE"
            for nm, P in LAD.items():
                if D["dte0"] and nm == "def":
                    P = None
                t = Lb.trade(i, fade, P)
                r[f"y_fd_{nm}"] = t["ret"] if t else np.nan
                r[f"x_fd_{nm}"] = t["i_out"] if t else np.nan
                if nm in FOLLOW_LAD:
                    t = Lb.trade(i, follow, P)
                    r[f"y_fl_{nm}"] = t["ret"] if t else np.nan
                    r[f"x_fl_{nm}"] = t["i_out"] if t else np.nan
            rows.append(r)
        if k % 10 == 0:
            print(k, d, len(rows), f"{time.time() - t0:.0f}s", flush=True)
    E = pd.DataFrame(rows)
    E.to_parquet(os.path.join(HERE, "ev1_found.parquet"))
    print("events", len(E), "sessions", E.day.nunique(), f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
