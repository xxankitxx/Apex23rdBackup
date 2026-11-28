"""the stretched-move fade (W-minute move of z em, read each minute) split by the gap context: does fading a move
that runs AGAINST the gap (i.e. buying back the gap's way) do better than fading one that runs with it?"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, lab1s
m = lab1s.meta(); ks = sorted(m)
def sub(d):
    if d < "2023-11-14": return "pre1"
    if d < "2024-11-14": return "pre2"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
ev = []
for j, d in enumerate(ks):
    s_ = sub(d)
    if j == 0 or not s_: continue
    D = m[d]; P = m[ks[j - 1]]
    if not D.get("em"): continue
    b = D["basis"]; c = np.asarray(D["c"], float) - b; h = np.asarray(D["h"], float) - b; l = np.asarray(D["l"], float) - b
    pcs = P["c"][-1] - P["basis"]; em = D["em"]; g = (c[0] * 0 + (np.asarray(D["o"], float)[0] - b) - pcs) / em
    ph, pl, pc = P["h"].max(), P["l"].min(), P["c"][-1]
    loc = (pc - pl) / (ph - pl) if ph > pl else 0.5; locg = loc if g > 0 else 1 - loc
    for W, z in ((20, 0.6), (20, 0.4), (60, 0.7)):
        last = {1: -999, -1: -999}
        for k in range(W, 345):
            mv = (c[k] - c[k - W]) / em
            if abs(mv) >= z:
                sd = -int(np.sign(mv))              # fade direction
                if k - last[sd] >= W:
                    last[sd] = k
                    e = c[k]
                    ev.append(dict(day=d, sub=s_, W=W, z=z, k=k, g=g, locg=locg, sd=sd, gs=int(np.sign(g)),
                                   r30=sd * (c[min(k + 30, 374)] - e) / em, r60=sd * (c[min(k + 60, 374)] - e) / em,
                                   mfe=(max(h[k + 1:k + 61].max() - e, 0) if sd > 0 else max(e - l[k + 1:k + 61].min(), 0)) / em,
                                   mae=(max(e - l[k + 1:k + 61].min(), 0) if sd > 0 else max(h[k + 1:k + 61].max() - e, 0)) / em))
E = pd.DataFrame(ev)
E["ctx"] = np.where(E.g.abs() < 0.2, "nogap", np.where(E.sd == E.gs, "fade->gapdir", "fade->against"))
E["rev"] = np.where((E.g.abs() >= 0.2) & (E.locg <= 0.4), "revgap", "other")
def t(v): return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 else np.nan
for (W, z), x in E.groupby(["W", "z"]):
    print(f"\n== fade W{W} z{z}")
    for key in ("ctx",):
        for c_, y in x.groupby(key):
            line = [f"{c_:14s}"]
            for sb in ("pre1", "pre2", "found"):
                q = y[y["sub"] == sb]
                line.append(f"{sb}: n={len(q):4d} r30={q.r30.mean():+.3f}({t(q.r30):+.1f}) r60={q.r60.mean():+.3f}({t(q.r60):+.1f}) mfe/mae={q.mfe.mean():.2f}/{q.mae.mean():.2f}")
            print("  ".join(line))
    y = x[(x.rev == "revgap") & (x.sd == x.gs)]
    line = ["revgap->gapdir"]
    for sb in ("pre1", "pre2", "found"):
        q = y[y["sub"] == sb]
        line.append(f"{sb}: n={len(q):4d} r30={q.r30.mean():+.3f}({t(q.r30):+.1f}) r60={q.r60.mean():+.3f}({t(q.r60):+.1f})")
    print("  ".join(line))
E.to_parquet("fade_ctx.parquet")
