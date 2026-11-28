"""label screen (model-priced ladder labels, normal days, found only): IV-confirmed continuation / IV-unconfirmed fade"""
import time, numpy as np, pandas as pd
t0 = time.time()
A = pd.read_parquet("found_normal_y.parquet")
A["z15"] = A.f_mom15 / A.c_em; A["z30"] = A.f_mom30 / A.c_em
days = A.day.to_numpy(); dl = np.unique(days); nd = len(dl)
dcode = np.searchsorted(dl, days)
mn = A.minute.to_numpy(); yce = A.y_CE.to_numpy(); ype = A.y_PE.to_numpy()
def screen(zc, thr, ivc, a, mode, cool=30):
    z = A[zc].to_numpy(); x = A[ivc].to_numpy()
    ok = np.isfinite(z) & np.isfinite(x) & (np.abs(z) >= thr) & (mn <= 330)
    cont = ok & (x >= a) if mode in ("both", "cont") else np.zeros(len(z), bool)
    fade = ok & (x <= -a) if mode in ("both", "fade") else np.zeros(len(z), bool)
    idx = np.flatnonzero(cont | fade)
    out = []; last = {}
    for k in idx:
        d = dcode[k]
        if mn[k] - last.get(d, -999) < cool:
            continue
        up = z[k] > 0
        ce = (up and cont[k]) or ((not up) and fade[k])
        y = yce[k] if ce else ype[k]
        if y == y:
            out.append((d, ce, y)); last[d] = mn[k]
    if not out:
        return None
    T = np.array(out, float)
    dd = np.bincount(T[:, 0].astype(int), weights=T[:, 2], minlength=nd)
    t = dd.mean() / (dd.std(ddof=1) / np.sqrt(nd))
    return dict(n=len(T), per_day=round(len(T) / nd, 2), mean=round(T[:, 2].mean(), 2), win=round(100 * (T[:, 2] > 0).mean(), 1), daysum=round(dd.sum(), 1), t=round(t, 2),
                ce=round(T[T[:, 1] == 1, 2].mean(), 2), pe=round(T[T[:, 1] == 0, 2].mean(), 2))
rows = []
for zc, thr in (("z15", 0.25), ("z15", 0.35), ("z30", 0.35), ("z30", 0.5)):
    for ivc in ("ivx15", "ivx5"):
        for a in (0.1, 0.25, 0.5):
            for mode in ("cont", "fade", "both"):
                r = screen(zc, thr, ivc, a, mode)
                if r:
                    rows.append(dict(z=zc, thr=thr, iv=ivc, a=a, mode=mode, **r))
# baselines: pure fade and pure continuation (no IV)
for zc, thr in (("z15", 0.25), ("z15", 0.35), ("z30", 0.35), ("z30", 0.5)):
    A["_one"] = 1.0
    for mode in ("cont", "fade"):
        r = screen(zc, thr, "_one", 0.0, mode) if mode == "cont" else None
        if mode == "fade":
            A["_m1"] = -1.0; r = screen(zc, thr, "_m1", 0.0, "fade")
        rows.append(dict(z=zc, thr=thr, iv="none", a=0, mode=mode, **r))
R = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(R.to_string())
print("variants", len(R), "secs", round(time.time() - t0))
