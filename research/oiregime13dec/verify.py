"""13 Dec: checks of the panel against the raw extracts. Prints only."""
import glob, os, numpy as np, pandas as pd
R = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(R, "out")
days = sorted(os.path.basename(p)[6:16] for p in glob.glob(os.path.join(O, "panel_*.npz")))
rows = []
for d in days:
    p = np.load(os.path.join(O, f"panel_{d}.npz"), allow_pickle=True)
    a = np.load(os.path.join(O, f"aux_{d}.npz"), allow_pickle=True)
    z = np.load(os.path.join(R, "..", "itm5dec", "out", f"opt_{d}.npz"), allow_pickle=True)
    K, K1, KC = p["K"], p["K_tape"], a["KC"]
    # 1 tape OI against chain snapshot OI at the same strike and time
    ct, coi = a["ct"], a["coi"]; oi1 = z["oi"]
    dif = []
    for n, t in enumerate(ct):
        i = int(t)
        if 60 <= i < 22501:
            for j, k in enumerate(z["K"]):
                jc = np.where(KC == k)[0]
                if len(jc):
                    col = oi1[max(0, i - 120):i + 1, j]
                    for s in range(2):
                        v = col[:, s][np.isfinite(col[:, s])]
                        c = coi[n, jc[0], s]
                        if len(v) and np.isfinite(c) and c > 0:
                            dif.append(min(abs(v - c)) / c)
    dif = np.array(dif)
    # 2 OI update cadence on tape: seconds between changes at the busiest strike
    j = np.nanargmax(np.nanmax(oi1[:, :, 0], axis=0)); x = oi1[:, j, 0]; x = x[np.isfinite(x)]
    ch = np.where(np.diff(x) != 0)[0]
    # 3 coverage
    F = p["agg_F"]; oi = p["oi"]; q = p["quoted"]; w = p["worth"]
    wq = np.nansum(np.where(q, w, 0)) / np.nansum(w)
    oq = np.nansum(np.where(p["oi_src"] == 1, oi, 0)) / np.nansum(oi)
    edge_c = np.nanmean(p["agg_cwall_K"] >= K[-1]); edge_p = np.nanmean(p["agg_pwall_K"] <= K[0])
    sv = np.nansum(p["buy"]) + np.nansum(p["sell"]); tv = np.nansum(p["vol"])
    rows.append(dict(day=d, exp=str(p["expiry"]), nK=len(K), nK_tape=len(K1), snaps=len(ct), snap_gap_s=float(np.median(np.diff(ct))) if len(ct) > 1 else np.nan,
                     oi_match_med=float(np.median(dif)) if len(dif) else np.nan, oi_match_p95=float(np.percentile(dif, 95)) if len(dif) else np.nan,
                     oi_tick_gap_s=float(np.median(np.diff(ch))) if len(ch) > 1 else np.nan,
                     F_nan=int(np.isnan(F).sum()), black_min=int(p["agg_blackout"].sum()), worth_quoted=wq, oi_on_tape=oq,
                     wall_at_edge_c=edge_c, wall_at_edge_p=edge_p, signed_share=sv / tv if tv else np.nan,
                     iv_nan=float(np.isnan(p["iv"]).mean()), fut_oi_nan=int(np.isnan(p["agg_fut_oi"]).sum()), spot_nan=int(np.isnan(p["agg_spot"]).sum()),
                     wpnl_c_cr=p["agg_wpnl_call"][-1] / 1e7, wpnl_p_cr=p["agg_wpnl_put"][-1] / 1e7,
                     first_seen_today=float(np.mean(p["first_seen"] == d))))
df = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)
print(df.round(3).to_string())
df.to_csv(os.path.join(O, "verify.csv"), index=False)
