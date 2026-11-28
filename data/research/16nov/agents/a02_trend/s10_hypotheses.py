"""s10: 26 trend-state vetoes written down BEFORE testing (what should hurt an option buyer in a pullback), each asked
of three samples:
  (1) c20_9y's 32 normal-day pullback trades on the 13 discovery sessions (within-day shuffle p, as lab.veto_test)
  (2) the 47 distinct pullback signals of the whole c20 family + twins on those sessions (mean return over the books)
  (3) the out-of-sample set: 393 pullback trades of the real c20_9x class on 135 normal sessions BEFORE the window
and, for the expiry-day breakouts (no out-of-sample set exists for them), of c20_9y's 56 expiry-day trades.
True = BLOCK. A missing item never blocks."""
from scanlib import perm_returns
from histlib import *


def col(g, it):
    return num(g["w_" + it]).to_numpy(float) if "w_" + it in g.columns else np.full(len(g), np.nan)


def reg(g):
    return g["w_regime"].astype(object).to_numpy() if "w_regime" in g.columns else np.array([None] * len(g), dtype=object)


with np.errstate(invalid="ignore"):
    H = [
        ("A1 against the day's move from the open", 'w["day_move_share"] < 0', lambda g: col(g, "day_move_share") < 0),
        ("A2 wrong side of VWAP", 'w["vwap_side_with"] == False', lambda g: col(g, "vwap_side_with") == 0),
        ("A3 far on the wrong side of VWAP", 'w["vwap_ext"] < -26', lambda g: col(g, "vwap_ext") < -26),
        ("A4 wrong 40 % of the day's range", 'w["pos_dir"] < 0.4', lambda g: col(g, "pos_dir") < 0.4),
        ("A5 the last hour moved against", 'w["dir60"] == -1', lambda g: col(g, "dir60") == -1),
        ("A6 below two of three moving averages", 'w["ma_stack"] <= 1', lambda g: col(g, "ma_stack") <= 1),
        ("B1 day efficiency very low", 'w["er_day"] < 0.05', lambda g: col(g, "er_day") < 0.05),
        ("B2 hour efficiency very low", 'w["er60"] < 0.05', lambda g: col(g, "er60") < 0.05),
        ("B3 many one-minute reversals", 'w["reversals60"] > 30', lambda g: col(g, "reversals60") > 30),
        ("B4 half-hour efficiency very low", 'w["er30"] < 0.07', lambda g: col(g, "er30") < 0.07),
        ("C1 at the day's extreme", 'w["pos_dir"] > 0.9', lambda g: col(g, "pos_dir") > 0.9),
        ("C2 stretched from VWAP (z > 2)", 'w["vwap_z"] > 2', lambda g: col(g, "vwap_z") > 2),
        ("C3 one-minute RSI high", 'w["rsi14_1m"] > 65', lambda g: col(g, "rsi14_1m") > 65),
        ("C4 z-score of 20 minutes high", 'w["z20"] > 1.5', lambda g: col(g, "z20") > 1.5),
        ("C5 VWAP stretch at the day's top decile", 'w["regime_ext_pct"] > 87', lambda g: col(g, "regime_ext_pct") > 87),
        ("C6 nothing given back", 'w["give"] < 0.1', lambda g: col(g, "give") < 0.1),
        ("D1 the 45-min impulse points the other way", 'w["imp_with"] == False', lambda g: col(g, "imp_with") == 0),
        ("D2 deep pullback (> half the impulse)", 'w["imp_depth"] > 0.5', lambda g: col(g, "imp_depth") > 0.5),
        ("D3 stale impulse (extreme > 15 min old)", 'w["imp_age_min"] > 15', lambda g: col(g, "imp_age_min") > 15),
        ("D4 shallow pullback (< a fifth)", 'w["imp_depth"] < 0.2', lambda g: col(g, "imp_depth") < 0.2),
        ("E1 clean 5-min move AGAINST the trade", 'w["regime"] == "DIRECTIONAL" and not w["regime_with"]  [history: er5 >= 0.35 and against]',
         lambda g: ((reg(g) == "DIRECTIONAL") & (col(g, "regime_with") == 0)) if "w_regime" in g.columns else ((col(g, "er5") >= 0.35) & (col(g, "regime_with") == 0))),
        ("E2 range or compression label", 'w["regime"] in ("RANGE", "COMPRESSION")  [history: er5 < 0.2]',
         lambda g: np.isin(reg(g), ["RANGE", "COMPRESSION"]) if "w_regime" in g.columns else (col(g, "er5") < 0.2)),
        ("F1 trending day (efficiency > 0.15)", 'w["er_day"] > 0.15', lambda g: col(g, "er_day") > 0.15),
        ("F2 no higher-highs structure", 'w["hh_hl5"] <= 1', lambda g: col(g, "hh_hl5") <= 1),
        ("F3 few one-minute bars our way", 'w["with_share30"] < 0.47', lambda g: col(g, "with_share30") < 0.47),
        ("F4 20-minute average sloping against", 'w["ma20_slope"] < 0', lambda g: col(g, "ma20_slope") < 0),
    ]


def disc_line(g, m, R):
    r = g.ret_pct.to_numpy(float)
    b = r[m]
    if not len(b):
        return "   0"
    p = float(((R @ m.astype(float)) <= b.sum() + 1e-12).mean())
    return f"{len(b):3d} on {g.day[m].nunique():2d}d  {int((b > 0).sum()):2d}W/{int((b <= 0).sum()):2d}L  sum {b.sum():+7.1f}  mean {b.mean():+6.2f} (kept {r[~m].mean():+6.2f})  p {p:.3f}"


df = load()
y = book(df, "c20_9y").reset_index(drop=True)
yn, ye = y[~y.expiry_day.astype(bool)].reset_index(drop=True), y[y.expiry_day.astype(bool)].reset_index(drop=True)
Rn, Re = perm_returns(yn), perm_returns(ye)
# distinct pullback signals of the family: one row per (day, side, trigger minute), photograph of the first book, mean return
fam = df[df.family.isin(["c20", "c20_twin"]) & ~df.expiry_day.astype(bool)].copy()
fam["tb"] = (fam.trigger_t.fillna(fam.t_in) // 60).astype(int)
mean_ret = fam.groupby(["day", "rr", "tb"]).ret_pct.mean()
u = fam.sort_values("book").drop_duplicates(["day", "rr", "tb"]).copy()
u["ret_pct"] = [mean_ret[(a, b, c)] for a, b, c in zip(u.day, u.rr, u.tb)]
u = u.reset_index(drop=True)
Ru = perm_returns(u)
F = hist("c20_9x")
F2 = hist("c20_9y_st15")
print(f"samples: c20_9y pullbacks {len(yn)} (mean {yn.ret_pct.mean():+.2f}); family signals {len(u)} (mean {u.ret_pct.mean():+.2f}); "
      f"out-of-sample c20_9x {len(F)} (mean {F.ret_pct.mean():+.2f}); out-of-sample st15 twin {len(F2)} (mean {F2.ret_pct.mean():+.2f}); "
      f"c20_9y expiry breakouts {len(ye)} (mean {ye.ret_pct.mean():+.2f})")
rows = []
for name, text, fn in H:
    print(f"\n{name}:  {text}")
    with np.errstate(invalid="ignore"):
        mn, mu, me, mh, mh2 = (np.nan_to_num(fn(g)).astype(bool) for g in (yn, u, ye, F, F2))
    print("   c20_9y pullbacks    ", disc_line(yn, mn, Rn))
    print("   family signals      ", disc_line(u, mu, Ru))
    a, a2 = line(F, mh), line(F2, mh2)
    if a["n"] >= 5:
        print(f"   OUT-OF-SAMPLE c20_9x  {a['n']:3d} on {a['days']:3d}d  {a['Wn']:3d}W/{a['L']:3d}L  sum {a['sum']:+7.1f}  mean {a['mean']:+6.2f} (kept {a['kept_mean']:+6.2f})  "
              f"p {a['p_diff']:.3f} | halves: {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f}")
        print(f"   OUT-OF-SAMPLE st15    {a2['n']:3d} on {a2['days']:3d}d  {a2['Wn']:3d}W/{a2['L']:3d}L  sum {a2['sum']:+7.1f}  mean {a2['mean']:+6.2f} (kept {a2['kept_mean']:+6.2f})  p {a2['p_diff']:.3f}")
    else:
        print("   OUT-OF-SAMPLE         too few", a["n"])
    print("   c20_9y EXPIRY brk   ", disc_line(ye, me, Re))
    rn = yn.ret_pct.to_numpy(float)
    rows.append(dict(name=name, text=text, disc_n=int(mn.sum()), disc_W=int((rn[mn] > 0).sum()), disc_sum=round(float(rn[mn].sum()), 1),
                     disc_p=round(float(((Rn @ mn.astype(float)) <= rn[mn].sum() + 1e-12).mean()), 3) if mn.any() else np.nan,
                     oos_n=a["n"], oos_mean=a.get("mean"), oos_kept=a.get("kept_mean"), oos_sum=a.get("sum"), oos_p=a.get("p_diff"),
                     oos_h1=a.get("h1_mean"), oos_h2=a.get("h2_mean"),
                     exp_n=int(me.sum()), exp_W=int((ye.ret_pct.to_numpy(float)[me] > 0).sum()), exp_sum=round(float(ye.ret_pct.to_numpy(float)[me].sum()), 1)))
T = pd.DataFrame(rows)
T.to_csv(os.path.join(HERE, "out_s10_hypotheses.csv"), index=False)
print("\n\nsummary (discovery pullbacks | out of sample | expiry breakouts):")
print(T.drop(columns=["text"]).to_string(index=False))
both = T[(T.disc_sum < 0) & (T.oos_mean < 0) & (T.oos_mean < T.oos_kept)]
print("\nblocked trades lose in the discovery sessions AND out of sample:", len(both))
print(both.drop(columns=["text"]).to_string(index=False))
