"""s22: does the draft's VWAP-side gate (R-022) also sort the FILLER's trades (t28_fill, SPOT-RETEST-FILL)?
Own trades, the shuffle test, and the filler alone in the account (holding and yielding)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60)
base = lab.account()
df = lab.trades()
g = df[(df.book == "t28_fill") & (df.ep_type == "SPOT-RETEST-FILL")].copy()
for v, gg in g.groupby(g.w_vwap_side_with.map(lambda x: None if pd.isna(x) else ("with VWAP side" if bool(x) else "against VWAP side"))):
    bd = gg.groupby("day").ret_pct.sum()
    print(f"filler own trades | {v:18s}: {len(gg):3d} trades on {gg.day.nunique()} days, win {gg.win.mean():.2f}, mean {gg.ret_pct.mean():+.2f} %, sum {gg.ret_pct.sum():+.1f}, "
          f"days up {(bd > 0).sum()} down {(bd < 0).sum()}")
print("shuffle test on the filler's own trades (block = against the VWAP side):")
gi = set(g.index)
dff = df[df.book == "t28_fill"]
# lab.veto_test works on whole books: restrict by hand with the same method
import random
blk = g[g.w_vwap_side_with == False]  # noqa: E712
obs = blk.ret_pct.sum()
rnd = random.Random(7)
by_day = {d: (gg.ret_pct.tolist(), int((gg.w_vwap_side_with == False).sum())) for d, gg in g.groupby("day")}  # noqa: E712
hits = sum(1 for _ in range(5000) if sum(sum(rnd.sample(v, k)) for v, k in by_day.values() if k) <= obs + 1e-12)
print(f"  blocks {len(blk)} of {len(g)} fillers ({int((blk.ret_pct <= 0).sum())} losers, {int((blk.ret_pct > 0).sum())} winners, sum {obs:+.1f} %, on {blk.day.nunique()} days); "
      f"shuffle p {hits / 5000:.3f}")
A, Bn = 11 * 3600, 13.5 * 3600
FIL = lambda t: t.get("ep_type") == "SPOT-RETEST-FILL"   # noqa: E731
G = {"filler only | no gate": lambda trig, t, w, taken: FIL(t),
     "filler only | R-022 vwap_side_with": lambda trig, t, w, taken: FIL(t) and bool(w["vwap_side_with"]) is True,
     "filler only | 11:00-13:30": lambda trig, t, w, taken: FIL(t) and A <= sod(trig) < Bn,
     "filler only | against VWAP side": lambda trig, t, w, taken: FIL(t) and bool(w["vwap_side_with"]) is False}
rows = []
for gn, cond in G.items():
    resh = lab.account(members=lab.LIVE_POOL + ["t28_fill"], admit=gate_for(["t28_fill"], cond))
    xh, ch = row(gn, resh, base, ["t28_fill"], n_perm=4000)
    resy, inf = ysim.run(["t28_fill"], cond=lambda trig, t, w, taken, gg, cond=cond: cond(trig, t, w, taken), base=base)
    ry, cy = ysim.line(gn, resy, base, inf, n_perm=4000)
    rows.append({"gate": gn, "h_diff": xh["diff"], "h_b/w": f"{xh['better']}/{xh['worse']}", "h_xbest": xh["diff_xbest"], "h_p": xh["p"], "h_n": xh["x_n"], "h_days": xh["x_days"],
                 "h_win": xh["x_win"], "h_ret": xh["x_ret"], "y_diff": ry["diff"], "y_b/w": f"{ry['better']}/{ry['worse']}", "y_xbest": ry["diff_xbest"], "y_p": ry["p"],
                 "y_n": ry["g_n"], "y_win": ry["g_win"], "y_ret": ry["g_sum"]})
    print(f"   {gn:36s} yield by day " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in cy["by_day"].items() if abs(v) > 1e-9))
print(pd.DataFrame(rows).to_string(index=False))
