"""13 Dec, flow step 4: absorption and exhaustion.     py -3.13 research/oiregime13dec/flow/s4_absorb.py

A. One-way option flow that the price does or does not follow (frozen before outcomes were looked at).
   Strike within 4 steps of the money, side s, minute m, trailing 5 minutes:
     imb = (B - S)/(B + S);  turn = rupees traded;  R5 = sum of the premium-response residual (rupees, s3_walls.py)
   EVENT: |imb| >= 0.20 and turn >= 1.5 x the strike-side's mean 5-minute turnover on the day so far (>= 30 minutes
   of history), px >= 2, no feed gap; one event a strike-side per 15 minutes.
   implied index direction dirn = sign(imb) x (+1 call, -1 put).
   ABSORBED: the residual went against the aggressor (sign(imb) x R5 <= 0);  FOLLOWED: with it (> 0).
   Outcome: dirn x move_h. Placebos: (i) the index's own last 5-minute direction at the same minutes
   (sign(F[m]-F[m-5]) x move_h); (ii) the same events laid on the next day of the same kind.
B. A wall's OI collapsing. K0 = the call (put) wall of 15 minutes ago, on tape. COLLAPSE: its OI fell >= 5 % in 15
   minutes while F is within 75 points of it or through it. 'Covering' if buyer-initiated closing rupees SC15 > LL15,
   else 'liquidation'. First minute after 30 without. Outcome: sgn x move_h (sgn +1 call wall, -1 put wall).
   Baseline: minutes with the same proximity rule and no collapse (OI change > -1 %), one per 30 minutes.
"""
import os
import numpy as np, pandas as pd
import flowlib as L

ev, wl = [], []
for day in L.DAYS:
    f = L.flow(day); r = np.load(os.path.join(L.OUT, f"resid_{day}.npz")); p = L.panel(day)
    K = f["K"].astype(float); F = f["F"]
    ok = ~f["after_gap"]; ok[:3] = False
    gap5 = L.trail((~ok).astype(float), 5) > 0
    n = (K[None] - np.round(F / 50)[:, None] * 50) / 50
    B5, S5, T5 = L.trail(np.where(ok[:, None, None], f["B"], 0), 5), L.trail(np.where(ok[:, None, None], f["S"], 0), 5), L.trail(np.where(ok[:, None, None], f["V_r"], 0), 5)
    R5 = L.trail(np.nan_to_num(r["res"]), 5)
    base = np.cumsum(T5, axis=0) / np.maximum(np.arange(1, L.M + 1), 1)[:, None, None]     # mean 5-min turnover so far
    base = np.vstack([np.full((1,) + base.shape[1:], np.nan), base[:-1]])                   # known before minute m
    o = L.fwd_outcomes(F)
    past5 = np.full(L.M, np.nan); past5[5:] = F[5:] - F[:-5]
    with np.errstate(all="ignore"):
        imb = (B5 - S5) / (B5 + S5)
    for s in (0, 1):
        for j in range(len(K)):
            last = -99
            for m in range(35, L.M - 5):
                if gap5[m] or abs(n[m, j]) > 4 or not np.isfinite(imb[m, j, s]) or m - last < 15:
                    continue
                if abs(imb[m, j, s]) >= 0.20 and T5[m, j, s] >= 1.5 * base[m, j, s] and f["px"][m, j, s] >= 2:
                    last = m
                    sg = np.sign(imb[m, j, s])
                    ev.append(dict(day=day, minute=m, K=K[j], side=s, n=n[m, j] * (1 if s == 0 else -1), sg=sg,
                                   dirn=sg * (1 if s == 0 else -1), imb=imb[m, j, s], turn_cr=T5[m, j, s] / L.CR,
                                   R5=R5[m, j, s], R5_pct=R5[m, j, s] / f["px"][m - 5, j, s],
                                   absorbed=bool(sg * R5[m, j, s] <= 0), past5=past5[m], expiry_day=bool(f["expiry_day"]),
                                   **{k: o[k][m] for k in ("move_5", "move_15", "move_30", "move_60", "range_30", "eff_30")}))
    # B: wall collapse
    gap15 = L.trail((~ok).astype(float), 15) > 0
    SC15, LL15 = L.trail(f["SC_r"], 15), L.trail(f["LL_r"], 15)
    for s, sgn, wcol in ((0, 1, "agg_cwall_K"), (1, -1, "agg_pwall_K")):
        wall = p[wcol]
        lastc = lastb = -99
        for m in range(20, 346):
            K0 = wall[m - 15]
            j = np.where(K == K0)[0]
            if gap15[m] or len(j) == 0:
                continue
            j = j[0]
            o0, o1 = f["oi"][m - 15, j, s], f["oi"][m, j, s]
            if not (o0 > 0) or sgn * (K0 - F[m]) > 75:
                continue
            ch = o1 / o0 - 1
            row = dict(day=day, minute=m, side=s, K=K0, dist=sgn * (K0 - F[m]), oi_chg=ch, oi0=o0, expiry_day=bool(f["expiry_day"]),
                       SC_cr=SC15[m, j, s] / L.CR, LL_cr=LL15[m, j, s] / L.CR, mv15=sgn * (F[m] - F[m - 15]),
                       **{f"adv{h}": sgn * o[f"move_{h}"][m] for h in (5, 15, 30, 60)}, range30=o["range_30"][m], eff30=o["eff_30"][m])
            if ch <= -0.05 and m - lastc >= 30:
                lastc = m
                wl.append(dict(row, kind="covering" if SC15[m, j, s] > LL15[m, j, s] else "liquidation"))
            elif ch > -0.01 and m - lastb >= 30:
                lastb = m
                wl.append(dict(row, kind="baseline"))
E = pd.DataFrame(ev); W = pd.DataFrame(wl)
E["disc"] = E.day <= "2026-11-20"; W["disc"] = W.day <= "2026-11-20"
E.to_parquet(os.path.join(L.OUT, "absorb_events.parquet")); W.to_parquet(os.path.join(L.OUT, "wall_collapse.parquet"))

# placebo (ii): the same events on the next day of the same kind
feat = pd.read_parquet(os.path.join(L.OUT, "feat.parquet"), columns=["day", "minute", "move_15", "move_30", "expiry_day"])
kind = feat.groupby("day").expiry_day.first()
def partner(d):
    same = [x for x in L.DAYS if kind[x] == kind[d]]
    return same[(same.index(d) + 1) % len(same)]
E["pday"] = E.day.map(partner)
E = E.merge(feat.rename(columns=dict(day="pday", move_15="pl_move_15", move_30="pl_move_30"))[["pday", "minute", "pl_move_15", "pl_move_30"]], on=["pday", "minute"], how="left")
out = []
P = out.append
for lab, A in (("DISCOVERY", E[E.disc]), ("HELD-BACK", E[~E.disc])):
    for exn, Bf in (("normal", A[~A.expiry_day]), ("expiry", A[A.expiry_day])):
        P(f"\n=== A. one-way flow events, {lab} {exn} days: {len(Bf)} events on {Bf.day.nunique()} days; absorbed share {Bf.absorbed.mean():.3f} ===")
        for nm, C in (("all one-way", Bf), ("ABSORBED", Bf[Bf.absorbed]), ("FOLLOWED", Bf[~Bf.absorbed]),
                      ("absorbed buys", Bf[Bf.absorbed & (Bf.sg > 0)]), ("absorbed sells", Bf[Bf.absorbed & (Bf.sg < 0)]),
                      ("followed buys", Bf[~Bf.absorbed & (Bf.sg > 0)]), ("followed sells", Bf[~Bf.absorbed & (Bf.sg < 0)])):
            s = f" {nm:15s} n={len(C):5d}"
            for h in (5, 15, 30, 60):
                s += f" | dirn x move_{h} {L.fmt(L.boot_mean(C.day, C.dirn * C[f'move_{h}']))}"
            P(s)
            P(f" {'':15s} placebo own-move x move_30 {L.fmt(L.boot_mean(C.day, np.sign(C.past5) * C.move_30))} | other-day dirn x move_30 {L.fmt(L.boot_mean(C.day, C.dirn * C.pl_move_30))} | dirn x past5 {L.fmt(L.boot_mean(C.day, C.dirn * C.past5))} | range_30 {L.fmt(L.boot_mean(C.day, C.range_30))}")
        for h in (15, 30):
            P(f" ABSORBED minus FOLLOWED, dirn x move_{h}: {L.fmt(L.boot_diff(Bf.day, Bf.dirn * Bf[f'move_{h}'], Bf.absorbed))}")
for lab, A in (("DISCOVERY", W[W.disc]), ("HELD-BACK", W[~W.disc])):
    for exn, Bf in (("normal", A[~A.expiry_day]), ("expiry", A[A.expiry_day])):
        P(f"\n=== B. wall OI collapse, {lab} {exn} days ===")
        for k in ("covering", "liquidation", "baseline"):
            C = Bf[Bf.kind == k]
            P(f" {k:11s} n={len(C):4d} on {C.day.nunique():2d} days | oi_chg {C.oi_chg.mean():+.3f} dist {C.dist.mean():+.0f} mv15 {C.mv15.mean():+.1f} | "
              + " | ".join(f"adv{h} {L.fmt(L.boot_mean(C.day, C[f'adv{h}']))}" for h in (15, 30, 60)) + f" | range30 {C.range30.mean():.0f}")
        C = Bf[Bf.kind != "liquidation"]
        P(f" covering minus baseline adv30: {L.fmt(L.boot_diff(C.day, C.adv30, C.kind == 'covering'))}")
open(os.path.join(L.OUT, "absorb.txt"), "w").write("\n".join(out))
print("\n".join(l for l in out if "DISCOVERY" in l or True))
