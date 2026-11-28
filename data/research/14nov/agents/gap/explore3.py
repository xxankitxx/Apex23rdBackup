import numpy as np, pandas as pd
T = pd.read_parquet("gapstats.parquet"); T["ag"] = T.g.abs()
T["sub"] = np.where(T.era == "found", "found", np.where(T.day < "2023-11-14", "pre1", "pre2"))
# outcome columns are in the GAP direction. A rule = (mask, direction multiplier: +1 follow gap, -1 fade gap, or array)
def tab(name, mask, mult, k=15):
    out = [name]
    for s in ("pre1", "pre2", "found"):
        x = T[(T["sub"] == s) & mask]
        mm = mult[x.index] if hasattr(mult, "__len__") else mult
        for col in (f"f{k}_60", f"f{k}_120", f"f{k}_eod"):
            v = (x[col] * mm)
            out.append(f"{s[:2]}{col[-3:]}={v.mean():+.2f}({v.mean()/ (v.std()/np.sqrt(len(v))) if len(v)>2 else 0:+.1f})")
        out.append(f"n={len(x)}")
    print("  ".join(out))
s15 = np.sign(T.m15); s5 = np.sign(T.m5); s30 = np.sign(T.m30)
for z in (0.2, 0.4, 0.7):
    big = T.ag >= z
    tab(f"gapgo z{z}", big, 1.0)
    tab(f"follow15 z{z}", big & (T.m15.abs() > 0.05), s15)
    tab(f"follow30 z{z}", big & (T.m30.abs() > 0.05), s30, k=30)
tab("follow15 small<0.2", (T.ag < 0.2) & (T.m15.abs() > 0.05), s15)
tab("out-range go", T.out != 0, 1.0)
tab("out-range follow15", (T.out != 0) & (T.m15.abs() > 0.05), s15)
tab("in-range big go", (T.out == 0) & (T.ag >= 0.3), 1.0)
tab("narrow prng<0.8 go z.2", (T.prng < 0.8) & (T.ag >= 0.2), 1.0)
tab("wide prng>1.4 go z.2", (T.prng > 1.4) & (T.ag >= 0.2), 1.0)
tab("exp day go z.2", (T.dte == 0) & (T.ag >= 0.2), 1.0)
tab("dte>=1 go z.2", (T.dte >= 1) & (T.ag >= 0.2), 1.0)
tab("rev15 strong (m15<-0.15) follow", (T.ag >= 0.3) & (T.m15 < -0.15), -1.0)
tab("cont15 strong (m15>0.15) follow", (T.ag >= 0.3) & (T.m15 > 0.15), 1.0)
