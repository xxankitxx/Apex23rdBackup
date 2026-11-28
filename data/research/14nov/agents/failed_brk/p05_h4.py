"""failed_brk 05: the same failed-break machine on the four-year 1-minute futures, BEFORE every arena split
(15 Nov 2022 - 13 Nov 2024: not found, not judged, not window, not the owner's holdout). Model-free: the forward
points the trade direction gained after the failure (close of the failure minute to h minutes later), in day-sigmas,
and a points-only exit (stop at the poke extreme + 4 pts, else the h-minute close). A direction check only; the
option result also pays theta and spread."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import lab1s, fb_lib

END = "2024-11-13"
M = lab1s.meta()
days = [d for d in sorted(M) if d <= END]


OD = sorted(M)


def events_day(m, W, fam, cs=(2.0, 6.0, 12.0), ww=30):
    S0 = np.asarray(m["c"], float) - float(m["basis"])
    kk = OD.index(m["day"])
    Pv = M[OD[kk - 1]] if kk else None
    em = float(m.get("em") or np.nan)
    if not em == em:
        return []
    out = []
    for sg in (1, -1):
        S = sg * S0
        if fam == "rw":
            ev = fb_lib._scan(S, "rw", W=W, age_min=2, t_from=10, t_to=345, cs=cs, ww=ww, pmax=0.5 * em)
        elif fam == "day":
            ev = fb_lib._scan(S, "day", age_min=2, t_from=15, t_to=345, cs=cs, ww=ww, pmax=0.5 * em)
        elif fam == "pdx":
            if Pv is None:
                continue
            lv = (np.nanmax(Pv["h"]) - Pv["basis"]) if sg > 0 else -(np.nanmin(Pv["l"]) - Pv["basis"])
            ev = fb_lib._scan(S, "pd", level=float(lv), age_min=10, t_from=5, t_to=345, cs=cs, ww=ww, pmax=0.5 * em)
        elif fam == "or15":
            ev = fb_lib._scan(S, "fix", level=float(np.nanmax(S[:15])), age_min=1, t_from=15, t_to=345, cs=cs, ww=ww, pmax=0.5 * em)
        for e in ev:
            e.update(sg=sg, em=em, fam=f"{fam}{W or ''}", dte=int(m["dte"]))
            k = e["k"]; ts = -sg
            for h in (15, 30, 60):
                j = min(len(S0) - 1, k + h, 365)
                e[f"g{h}"] = ts * (S0[j] - S0[k]) / em
            # points exit: stop at the poke extreme + 4 (in S terms Lv + P + 4), else the 30-minute close
            stop = e["Lv"] + e["P"] + 4.0
            seg = S[k + 1:min(len(S), k + 31, 366)]
            hit = np.flatnonzero(seg >= stop)
            xe = stop if len(hit) else (seg[-1] if len(seg) else S[k])
            e["gx"] = (S[k] - xe) / em
            out.append(e)
    return out


rows = []
for d in days:
    m = M[d]
    if m.get("c") is None or len(m["c"]) < 300:
        continue
    for fam, W in (("rw", 20), ("rw", 60), ("day", None), ("or15", None), ("pdx", None)):
        for e in events_day(m, W, fam):
            e["day"] = d; e["minute"] = e["k"]
            rows.append(e)
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(HERE, "h4_events_pre.parquet"))
E["exp"] = E.dte == 0
print(len(days), "sessions,", len(E), "events")
g = E.groupby(["fam", "c", "exp"])
E["mb"] = pd.cut(E.minute, [0, 45, 90, 150, 240, 300, 380])
E["ttfb"] = pd.cut(E.ttf, [0, 3, 7, 15, 30])
for keys in (["fam", "exp", "mb"], ["fam", "exp", "ttfb"]):
    print(E.groupby(keys, observed=True).agg(n=("g30", "size"), g30=("g30", "mean"), gx=("gx", "mean")).round(4).to_string())
print(g.agg(n=("g30", "size"), g15=("g15", "mean"), g30=("g30", "mean"), g60=("g60", "mean"), gx=("gx", "mean"),
            hit30=("g30", lambda x: (x > 0).mean())).round(4).to_string())
