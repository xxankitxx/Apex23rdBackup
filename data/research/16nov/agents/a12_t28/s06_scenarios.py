"""s06: each distinct behaviour's OWN trades by scenario. Nine coarse splits fixed before looking (see SPLITS).
One representative per behaviour:
  EXP_RETEST   lvl_trail_re on expiry days (12-min retest breakout, 12-pt spot trail, 10-min max hold, re-entry)
  PULLBACK     lvl_trail_re on other days (45-min spot pullback; origin stop / level book / -10 % hard stop / gain trail)
  PULLBACK20   t28_dur20 on other days (the same, impulse must have taken >= 20 min)
  PB_GATE      edge_gate_trail on other days (the same pullback behind the buyer-edge gate gamma/theta)
  PB_BRACKET   edge_bracket_only on other days (the same pullback, exits premium +20 / -10, 30 min)
  FILLER       t28_fill's SPOT-RETEST-FILL trades (12-min retest breakout on normal days, exits +10 / -7 premium)
  RETEST_ALL   edge_breakout (12-min retest breakout every day behind the buyer-edge gate, exits +20 / -10, 30 min)
  FWD_PB       t28_fwd on other days (the pullback measured on the put-call-parity forward)
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()


def sel(book, ep=None, expiry=None):
    g = df[df.book == book]
    if ep:
        g = g[g.ep_type == ep]
    if expiry is not None:
        g = g[g.expiry_day == expiry]
    return g.copy()


KINDS = {
    "EXP_RETEST": sel("lvl_trail_re", "SPOT-RETEST", True),
    "PULLBACK": sel("lvl_trail_re", "SPOT-PULLBACK", False),
    "PULLBACK20": sel("t28_dur20", "SPOT-PULLBACK", False),
    "PB_GATE": sel("edge_gate_trail", "SPOT-PULLBACK", False),
    "PB_BRACKET": sel("edge_bracket_only", "SPOT-PULLBACK", False),
    "FILLER": sel("t28_fill", "SPOT-RETEST-FILL", False),
    "RETEST_ALL": sel("edge_breakout"),
    "FWD_PB": sel("t28_fwd", "SPOT-PULLBACK", False),
}


def tod(s):
    return "1 <11:00" if s < 11 * 3600 else ("2 11:00-13:30" if s < 13.5 * 3600 else "3 >=13:30")


SPLITS = {
    "time of day": lambda g: g.sod_in.map(tod),
    "day before expiry": lambda g: g.w_day_before_expiry.map(lambda v: "yes" if v is True or v == True else "no"),  # noqa: E712
    "day trend er_day>=0.10": lambda g: g.w_er_day.map(lambda v: None if pd.isna(v) else ("trend" if v >= 0.10 else "range")),
    "regime DIRECTIONAL": lambda g: g.w_regime.map(lambda v: None if pd.isna(v) else ("DIRECTIONAL" if v == "DIRECTIONAL" else "other")),
    "regime_with": lambda g: g.w_regime_with.map(lambda v: None if pd.isna(v) else ("with" if bool(v) else "against")),
    "rv_ratio>=1": lambda g: g.w_rv_ratio.map(lambda v: None if pd.isna(v) else ("vol rising" if v >= 1.0 else "vol falling")),
    "straddle DECAYING": lambda g: g.w_strad_state.map(lambda v: None if pd.isna(v) else ("DECAYING" if v == "DECAYING" else "not decaying")),
    "range_vs_strad>=1": lambda g: g.w_range_vs_strad.map(lambda v: None if pd.isna(v) else ("range>=straddle" if v >= 1.0 else "range<straddle")),
    "vix>=16.7": lambda g: g.w_vix.map(lambda v: None if pd.isna(v) else ("vix high" if v >= 16.7 else "vix low")),
}


def table(g, lab_):
    rows = []
    for v, gg in g.groupby(lab_):
        byday = gg.groupby("day").ret_pct.sum()
        rows.append({"bucket": v, "n": len(gg), "days": gg.day.nunique(), "win": round(gg.win.mean(), 2), "mean": round(gg.ret_pct.mean(), 2),
                     "sum": round(gg.ret_pct.sum(), 1), "days+": int((byday > 0).sum()), "days-": int((byday < 0).sum()),
                     "sum_xbestday": round(byday.sum() - byday.max(), 1), "worst_day": round(byday.min(), 1)})
    return pd.DataFrame(rows)


allrows = []
for k, g in KINDS.items():
    byday = g.groupby("day").ret_pct.sum()
    print(f"\n================ {k}: {len(g)} trades on {g.day.nunique()} days, win {g.win.mean():.2f}, mean {g.ret_pct.mean():+.2f} %, sum {g.ret_pct.sum():+.1f}, "
          f"days+ {(byday > 0).sum()} days- {(byday < 0).sum()}, without best day {byday.sum() - byday.max():+.1f}")
    print("   by day: " + "  ".join(f"{d[5:]} {v:+.0f}({n})" for d, v, n in zip(byday.index, byday.values, g.groupby('day').size().values)))
    for name, fn in SPLITS.items():
        if k == "EXP_RETEST" and name == "day before expiry":
            continue
        lab_ = fn(g)
        t = table(g, lab_)
        t.insert(0, "split", name)
        t.insert(0, "kind", k)
        allrows.append(t)
        print(t.drop(columns="kind").to_string(index=False))
pd.concat(allrows).to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s06_scenarios.csv", index=False)
