"""13 Dec, flow step 5: is option flow informed? Pooled regression, fitted on discovery days, scored on held-back days.

    py -3.13 research/oiregime13dec/flow/s5_informed.py

Rows: every 5th minute from 09:45, not after a feed gap. All series causal. w = 15 minutes (5 as the one variant).
  y_h   = move_h / (sd1 * sqrt(h))                     sd1 = sd of one-minute changes of F on the day so far
  ret   = (F[m] - F[m-w]) / (sd1 * sqrt(w))            the index's own recent move        (control)
  ffl   = futures (buy - sell), trailing w, / day-so-far sd of the same trailing sum      (control)
  odf   = option signed delta flow sum_K (B - S) x delta, trailing w, same scaling        (tested)
  odo   = its opening part sum (LO - WR) x delta;  odc = its closing part sum (SC - LL) x delta
  otm   = LO_c(o13+o4p) - LO_p(o13+o4p) rupees, same scaling
Model C: y ~ 1 + ret + ffl.   Model F: C + odf.   Model G: C + odo + odc + otm.
Coefficients with a day-cluster bootstrap (1000). Held-back score: gain = 1 - SSE(model)/SSE(C), both fitted on
discovery only; bootstrap over held-back days.
"""
import os, sys
import numpy as np, pandas as pd
import flowlib as L

df = pd.read_parquet(os.path.join(L.OUT, "feat.parquet"))
df["sflow"] = df.dflow_c + df.dflow_p
df["dop"] = df.dopen_c + df.dopen_p
df["dcl"] = df.dclose_c + df.dclose_p
df["otm"] = df.LO_c_o13 + df.LO_c_o4p - df.LO_p_o13 - df.LO_p_o4p

def make(w):
    out = []
    for d, g in df.groupby("day"):
        g = g.reset_index(drop=True)
        ok = (~g.after_gap.values) & (g.minute.values >= 3)
        F = g.F.values
        r = np.diff(F, prepend=np.nan)
        sd1 = pd.Series(np.where(ok, r, np.nan)).expanding(20).std().values
        o = dict(day=d, minute=g.minute.values, expiry_day=g.expiry_day.values, disc=g.disc.values)
        gapw = L.trail(~ok, w) > 0
        ret = np.full(len(F), np.nan); ret[w:] = F[w:] - F[:-w]
        o["ret"] = ret / (sd1 * np.sqrt(w))
        for nm, col in (("ffl", "fflow"), ("odf", "sflow"), ("odo", "dop"), ("odc", "dcl"), ("otm", "otm")):
            x = L.trail(np.where(ok, g[col].values, 0), w)
            sd = pd.Series(np.where(gapw, np.nan, x)).expanding(30).std().values
            o[nm] = x / sd
        for h in (5, 15, 30, 60):
            o[f"y{h}"] = g[f"move_{h}"].values / (sd1 * np.sqrt(h))
        o = pd.DataFrame(o)
        o = o[(o.minute >= 30) & (o.minute % 5 == 0) & ~gapw]
        out.append(o)
    return pd.concat(out, ignore_index=True)

def ols(X, y):
    X1 = np.column_stack([np.ones(len(X)), X])
    return np.linalg.lstsq(X1, y, rcond=None)[0]

def pred(b, X):
    return b[0] + X @ b[1:]

MODELS = dict(C=["ret", "ffl"], F=["ret", "ffl", "odf"], G=["ret", "ffl", "odo", "odc", "otm"])
lines = []
for w in (15, 5):
    D = make(w)
    for scope, sel in (("normal days", ~D.expiry_day), ("expiry days", D.expiry_day)):
        S = D[sel]
        for h in (5, 15, 30, 60):
            cols = ["ret", "ffl", "odf", "odo", "odc", "otm", f"y{h}"]
            A = S.dropna(subset=cols)
            A = A[np.isfinite(A[cols]).all(axis=1)]
            A[cols] = A[cols].clip(-6, 6)
            dsc, hld = A[A.disc], A[~A.disc]
            lines.append(f"\n## w={w} h={h} {scope}: discovery {dsc.day.nunique()} days {len(dsc)} rows | held-back {hld.day.nunique()} days {len(hld)} rows")
            for nm, xs in MODELS.items():
                y = f"y{h}"
                fn = lambda fr: ols(fr[xs].values, fr[y].values)[1:]
                for lab, part in (("disc", dsc), ("held", hld)):
                    pt, lo, hi = L.boot_days(part, fn, n=400)
                    lines.append(f"  {nm} {lab}: " + "  ".join(f"{x} {p:+.3f} [{a:+.3f},{b:+.3f}]{'*' if a * b > 0 else ''}" for x, p, a, b in zip(xs, pt, lo, hi)))
                if nm != "C":
                    bC = ols(dsc[MODELS["C"]].values, dsc[y].values); bM = ols(dsc[xs].values, dsc[y].values)
                    def gain(fr):
                        eC = fr[y].values - pred(bC, fr[MODELS["C"]].values); eM = fr[y].values - pred(bM, fr[xs].values)
                        return 1 - (eM ** 2).sum() / (eC ** 2).sum()
                    def r2c(fr):
                        eC = fr[y].values - pred(bC, fr[MODELS["C"]].values)
                        return 1 - (eC ** 2).sum() / (fr[y].values ** 2).sum()
                    pt, lo, hi = L.boot_days(hld, gain, n=1000)
                    per = hld.groupby("day").apply(gain)
                    k, n, pv = L.sign_test(per.values)
                    lines.append(f"  {nm} held-back gain over C: {pt:+.4f} [{lo:+.4f},{hi:+.4f}]  better on {k}/{n} days (p={pv:.2f});  in-sample gain {gain(dsc):+.4f};  C itself against zero-forecast on held-back {r2c(hld):+.4f}")
open(os.path.join(L.OUT, "informed.txt"), "w").write("\n".join(lines))
print("\n".join(l for l in lines if l.startswith("\n##") or "gain" in l or l.strip().startswith("F ")))
