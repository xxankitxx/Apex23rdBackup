"""13 Dec, flow step 3b: tables from out/approach.parquet, discovery beside held-back, wall beside round-number placebo.
    py -3.13 research/oiregime13dec/flow/s3_report.py
Because walls sit further from F than the nearest round strike at the moment of approach, wall and round episodes are
compared inside one linear model:  outcome ~ 1 + dist + mv15 + is_wall   (day-cluster bootstrap on the is_wall term).
Three hypotheses were read off the DISCOVERY wall episodes and frozen before the held-back run:
  H1 premium held up at the wall strike on the way in (E15 > 0)  -> more breaches, more follow-through
  H2 aggressive writing above aggressive buying in the opening flow at the wall strike (wr_share > 0.5) -> fewer breaches
  H3 sell-side resting quantity in the wall's option grew (dtsq > 0) -> less follow-through
Each is also run on the round-number (non-wall) episodes as the placebo."""
import os, sys
import numpy as np, pandas as pd
import flowlib as L
ap = pd.read_parquet(os.path.join(L.OUT, "approach.parquet"))
ap = ap[ap.on_tape & ap.adv30.notna()].copy()
ap["breach30"] = ap.breach30.astype(float)
ap["rev30"] = (ap.adv30 < 0).astype(float)
ap["is_wall"] = (ap.kind == "wall").astype(float)
out = []
P = out.append
def lpm(fr, y):
    X = np.column_stack([np.ones(len(fr)), fr.dist.values, fr.mv15.values, fr.is_wall.values])
    return np.linalg.lstsq(X, fr[y].values, rcond=None)[0][3]
def mean_line(C, cols):
    return "  ".join(f"{v} {np.nanmean(C[v]):+.3f}" for v in cols)
for lab, A in (("DISCOVERY", ap[ap.disc]), ("HELD-BACK", ap[~ap.disc])):
    for exn, B in (("normal", A[~A.expiry_day]), ("expiry", A[A.expiry_day]), ("all", A)):
        P(f"\n=== {lab} {exn} days ===")
        for kind in ("wall", "round"):
            C = B[B.kind == kind]
            P(f" {kind}: {len(C)} episodes on {C.day.nunique()} days (call {int((C.side == 0).sum())}, put {int((C.side == 1).sum())})")
            P("   " + mean_line(C, ["dist", "mv15", "breach30", "rev30", "adv15", "adv30", "adv60", "range30", "eff30"]))
            P("   " + mean_line(C, ["dtsq", "dtbq", "book_tilt", "spread_pct", "E15_pct", "a15", "wr_share", "open_net"]))
        if B.day.nunique() >= 3 and (B.kind == "wall").sum() > 5:
            for y in ("breach30", "adv30", "range30", "dtsq", "dtbq", "E15_pct", "wr_share"):
                pt, lo, hi = L.boot_days(B, lambda fr: lpm(fr, y), n=1000)
                P(f"   is_wall effect on {y} at equal dist and mv15: {pt:+.3f} [{lo:+.3f},{hi:+.3f}]{' *' if lo * hi > 0 else ''}")
        for kind in ("wall", "round"):
            W = B[B.kind == kind]
            for hn, v, cut in (("H1 premium held up", "E15_pct", 0.0), ("H2 writing>buying", "wr_share", 0.5), ("H3 sell rest grew", "dtsq", 0.0)):
                y_, n_ = W[W[v] > cut], W[W[v] <= cut]
                if len(y_) < 2 or len(n_) < 2:
                    P(f"   {kind} {hn}: yes n={len(y_)} no n={len(n_)} (too few)"); continue
                def d(fr, col):
                    a, b = fr[fr[v] > cut][col], fr[fr[v] <= cut][col]
                    return a.mean() - b.mean() if len(a) and len(b) else np.nan
                s = f"   {kind} {hn}: yes n={len(y_)} breach {y_.breach30.mean():.2f} adv30 {y_.adv30.mean():+.1f} | no n={len(n_)} breach {n_.breach30.mean():.2f} adv30 {n_.adv30.mean():+.1f}"
                if W.day.nunique() >= 3:
                    for col in ("breach30", "adv30"):
                        pt, lo, hi = L.boot_days(W, lambda fr: d(fr, col), n=1000)
                        s += f" | diff {col} {pt:+.2f} [{lo:+.2f},{hi:+.2f}]{' *' if lo * hi > 0 else ''}"
                P(s)
open(os.path.join(L.OUT, "walls.txt"), "w").write("\n".join(out))
print("\n".join(out))
