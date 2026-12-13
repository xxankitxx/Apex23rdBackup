"""13 Dec, flow step 7: supporting tables for findings.md (no new hypotheses; descriptive checks and confound checks).
    py -3.13 research/oiregime13dec/flow/s7_extra.py      -> out/extra.txt, out/strike_cum.parquet, out/onsets.csv"""
import os
import numpy as np, pandas as pd
import flowlib as L
out = []
P = out.append
# 1. per-strike cumulative quadrants at the close; share of volume that changed OI; signing against the index move
cum, sb = [], []
for day in L.DAYS:
    f = L.flow(day)
    ok = ~f["after_gap"]; ok[:3] = False
    K = f["K"]; F = f["F"]
    for s in (0, 1):
        d = {q: np.where(ok[:, None], f[q + "_r"][:, :, s], 0).sum(0) / L.CR for q in ("LO", "WR", "SC", "LL", "V")}
        for j, k in enumerate(K):
            cum.append(dict(day=day, K=int(k), side="CE" if s == 0 else "PE", oi_close=f["oi"][-1, j, s],
                            **{q + "_cr": d[q][j] for q in d}, doi=np.where(ok, f["dOI"][:, j, s], 0).sum()))
    r = np.diff(F, prepend=np.nan)
    sd = np.nanstd(r[ok])
    # flows credited to minute m come mostly from minute m-1..m: use the two-minute index change ending at m
    r2 = np.full(L.M, np.nan); r2[2:] = F[2:] - F[:-2]
    for s in (0, 1):
        B, S = f["B"][:, :, s].sum(1), f["S"][:, :, s].sum(1)
        for nm, sel in (("up", ok & (r2 > sd)), ("down", ok & (r2 < -sd)), ("flat", ok & (np.abs(r2) <= 0.5 * sd))):
            sb.append(dict(day=day, side=s, state=nm, b=B[sel].sum() / max(B[sel].sum() + S[sel].sum(), 1)))
    V, D = np.where(ok[:, None, None], f["V"], 0), np.where(ok[:, None, None], np.minimum(np.abs(f["dOI"]), f["V"]), 0)
    sb.append(dict(day=day, side=-1, state="doi_share", b=D.sum() / V.sum()))
C = pd.DataFrame(cum); C.to_parquet(os.path.join(L.OUT, "strike_cum.parquet"))
SB = pd.DataFrame(sb)
for part, days in (("DISCOVERY", L.DISC), ("HELD-BACK", L.HELD)):
    X = SB[SB.day.isin(days)]
    P(f"{part}: share of traded quantity that is a net OI change (floor on position-changing volume): mean {X[X.state == 'doi_share'].b.mean():.3f}, range {X[X.state == 'doi_share'].b.min():.3f}-{X[X.state == 'doi_share'].b.max():.3f}")
    for s, sn in ((0, "calls"), (1, "puts")):
        t = X[X.side == s].pivot(index="day", columns="state", values="b")
        k, n, pv = L.sign_test((t.up - t.down).values)
        P(f"  {sn}: buyer-signed share of signed volume when the index rose > 1 sd in 2 min {t.up.mean():.3f}, flat {t.flat.mean():.3f}, fell {t.down.mean():.3f}; up > down on {k}/{n} days")
P("")
# 2. who acts in a push: sign of the net opening rupees on each side in trend minutes
lb = pd.read_parquet(os.path.join(L.OUT, "labels_with_outcomes.parquet"))
lb["disc"] = lb.day <= "2026-11-20"
lb = lb[~lb.gap & lb.z15.notna()]
for part, A in (("DISCOVERY", lb[lb.disc]), ("HELD-BACK", lb[~lb.disc])):
    for exn, B in (("normal", A[~A.expiry_day]), ("expiry", A[A.expiry_day])):
        up, dn = B[B.z15 >= 1], B[B.z15 <= -1]
        def dd(X, col):
            per = X.groupby("day")[col].mean()
            k, n, pv = L.sign_test(per.values)
            return f"{X[col].mean():+.2f} cr ({k}/{n} days +)"
        P(f"{part} {exn}: push UP minutes n={len(up)}: call net opening {dd(up, 'nop_c_cr')}, put net opening {dd(up, 'nop_p_cr')} | "
          f"push DOWN n={len(dn)}: call {dd(dn, 'nop_c_cr')}, put {dd(dn, 'nop_p_cr')} | no push: call {B[B.z15.abs() < 1].nop_c_cr.mean():+.2f}, put {B[B.z15.abs() < 1].nop_p_cr.mean():+.2f}")
        P(f"    threatened side's OI falling (nop <= 0): up {100 * (up.nop_c_cr <= 0).mean():.0f}% of minutes, down {100 * (dn.nop_p_cr <= 0).mean():.0f}%;  other side's OI rising: up {100 * (up.nop_p_cr > 0).mean():.0f}%, down {100 * (dn.nop_c_cr > 0).mean():.0f}%")
P("")
# 3. LIQUIDATION against NEUTRAL, per day
lb["nrange"] = lb.range_30 / (lb.sd1 * np.sqrt(30))
for part, A in (("DISCOVERY", lb[lb.disc]), ("HELD-BACK", lb[~lb.disc])):
    B = A[~A.expiry_day]
    per = B[B.regime_on == "LIQUIDATION"].groupby("day").nrange.mean() - B[B.regime_on == "NEUTRAL"].groupby("day").nrange.mean()
    k, n, pv = L.sign_test(per.dropna().values)
    hrs = B[B.regime_on == "LIQUIDATION"].minute
    P(f"{part} normal: LIQUIDATION minus NEUTRAL nrange per day: mean {per.mean():+.3f}, lower on {n - k}/{n} days (p={pv:.3f}); clock of LIQUIDATION minutes: quartiles {np.percentile(hrs, [25, 50, 75]).astype(int)} (minute of session)")
P("")
# 4. round-number H3 at equal distance and approach speed
ap = pd.read_parquet(os.path.join(L.OUT, "approach.parquet"))
ap = ap[ap.on_tape & ap.adv30.notna()].copy()
ap["breach30"] = ap.breach30.astype(float); ap["g"] = (ap.dtsq > 0).astype(float)
def lpm(fr):
    X = np.column_stack([np.ones(len(fr)), fr.dist.values, fr.mv15.values, fr.g.values])
    return np.linalg.lstsq(X, fr.breach30.values, rcond=None)[0][3]
for part, A in (("DISCOVERY", ap[ap.disc]), ("HELD-BACK", ap[~ap.disc])):
    for kind in ("round", "wall"):
        pt, lo, hi = L.boot_days(A[A.kind == kind], lpm, n=300)
        P(f"{part} {kind}: breach30 ~ dist + mv15 + [sell-side resting grew]: effect {pt:+.3f} [{lo:+.3f},{hi:+.3f}]")
P("")
# 5. residual by bucket
rb = pd.read_csv(os.path.join(L.OUT, "resid_bucket.csv"))
rb["e_pct"] = 100 * rb.e_mean / rb.px; rb["res_pct"] = 100 * rb.res_mean / rb.px; rb["eabs_pct"] = 100 * rb.e_abs / rb.px
P("premium-response residual per minute as % of price, mean over days (res = all, e = strike-specific, |e| = its mean size):")
P(rb.groupby(["expiry_day", "side", "bucket"])[["res_pct", "e_pct", "eabs_pct"]].mean().round(4).to_string())
# 6. dated onsets worth listing: episodes of the non-default regimes that lasted >= 10 minutes
ep = pd.read_csv(os.path.join(L.OUT, "episodes.csv"))
on = ep[(~ep.regime.isin(["NEUTRAL", "QUIET"])) & (ep.duration >= 10)].copy()
on.to_csv(os.path.join(L.OUT, "onsets.csv"), index=False)
P(f"\nepisodes >= 10 minutes outside NEUTRAL/QUIET: {len(on)} on {on.day.nunique()} days; by regime: {on.regime.value_counts().to_dict()}")
open(os.path.join(L.OUT, "extra.txt"), "w").write("\n".join(out))
print("\n".join(out))
