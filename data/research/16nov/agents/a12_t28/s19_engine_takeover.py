"""s19: cross-check. While this investigation ran, the engine's offline twin (apex/conductor/account_sim.py) gained
the same arbitration under another name: pool members have a tier, and a tier-1 (c20) trigger TAKES OVER the account
from a tier-2 trade, priced by a caller-supplied price_at(held_trade, when). Here the engine's own twin is run with
ysim's price source (fastlab bid one second later) and compared with ysim's independent walk.
Then the gate the draft pool of 17 Nov puts on lvl_trail_re (register rule R-022: vwap_side_with true) is measured
on the same bench, next to the ungated book and the 11:00-13:30 window."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, sod
import ysim
import pandas as pd
import warnings

from apex.conductor import account_sim as sim

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t0 = time.time()
base = lab.account()
sb = lab.summary(base)
print("live account (README baseline):", sb["sum_pct"], "trades", sb["trades"])
B = lab.books_by_day()
A, Bn = 11 * 3600, 13.5 * 3600


def engine_takeover(guest, cond=None):
    """the engine's twin: c20 five = tier 1, guest = tier 2, take-over priced by fastlab's bid one second later."""
    ms = lab._members(lab.LIVE_POOL + [{"book": guest, "tier": 2}])
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for day in lab.DISCOVERY:
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}

        def price_at(held, when, day=day):
            px, _how = ysim.bid_at(day, held, when)
            return px
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[day] = sim.simulate_day(day, books, ms, order, admit=gate_for([guest], cond) if cond else None, price_at=price_at)
    return out


COND = {
    "no gate": None,
    "R-022 vwap_side_with": lambda trig, t, w, taken: bool(w["vwap_side_with"]) is True,
    "11:00-13:30": lambda trig, t, w, taken: A <= sod(trig) < Bn,
    "11:00-13:30 and vwap_side_with": lambda trig, t, w, taken: A <= sod(trig) < Bn and bool(w["vwap_side_with"]) is True,
    "NOT vwap_side_with (the trades R-022 refuses)": lambda trig, t, w, taken: bool(w["vwap_side_with"]) is False,
}
rows = []
for name, cond in COND.items():
    # 1. holding guest (today's account)
    resh = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], cond) if cond else None)
    xh, ch = row(name, resh, base, ["lvl_trail_re"], n_perm=4000)
    # 2. ysim's yielding walk
    cy = (lambda trig, t, w, taken, g, cond=cond: cond(trig, t, w, taken)) if cond else None
    resy, info = ysim.run(["lvl_trail_re"], cond=cy, base=base)
    ry, cyc = ysim.line(name, resy, base, info, n_perm=4000)
    # 3. the engine's own take-over twin
    try:
        rese = engine_takeover("lvl_trail_re", cond)
        se = lab.summary(rese); ce = lab.compare(rese, base, show=False, n_perm=4000)
        tk = sum(rese[d]["counts"].get("takeover", 0) for d in rese)
        eng = {"ENGINE_sum": se["sum_pct"], "e_diff": ce["sum_diff"], "e_b/w": f"{ce['better']}/{ce['worse']}", "e_takeovers": tk,
               "e_guest_n": se["owners"].get("lvl_trail_re", 0)}
    except Exception as e:  # the engine file is being edited tonight
        eng = {"ENGINE_sum": None, "e_diff": None, "e_b/w": repr(e)[:40], "e_takeovers": None, "e_guest_n": None}
    rows.append(dict({"gate on lvl_trail_re": name, "HOLD_diff": xh["diff"], "h_b/w": f"{xh['better']}/{xh['worse']}", "h_xbest": xh["diff_xbest"], "h_p": xh["p"], "h_n": xh["x_n"],
                      "h_days": xh["x_days"], "h_win": xh["x_win"], "h_ret": xh["x_ret"],
                      "YSIM_sum": ry["sum"], "y_diff": ry["diff"], "y_b/w": f"{ry['better']}/{ry['worse']}", "y_xbest": ry["diff_xbest"], "y_p": ry["p"], "y_n": ry["g_n"],
                      "y_win": ry["g_win"], "y_ret": ry["g_sum"], "y_cut": ry["g_cut"]}, **eng))
    print(f"   {name}: yield by day " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in cyc["by_day"].items() if abs(v) > 1e-9))
print(pd.DataFrame(rows).to_string(index=False))
print(f"[{time.time() - t0:.0f} s]")

# the own-trade record of the split the draft rule uses
df = lab.trades()
g = df[df.book == "lvl_trail_re"].copy()
g["side"] = g.w_vwap_side_with.map(lambda v: None if pd.isna(v) else ("with VWAP side" if bool(v) else "against VWAP side"))
for (kind, side), gg in g.groupby([g.expiry_day.map({True: "expiry retest", False: "pullback"}), "side"]):
    bd = gg.groupby("day").ret_pct.sum()
    print(f"lvl_trail_re own trades | {kind:14s} | {side:18s}: {len(gg):3d} trades on {gg.day.nunique()} days, win {gg.win.mean():.2f}, mean {gg.ret_pct.mean():+.2f} %, sum {gg.ret_pct.sum():+.1f}, "
          f"days up {(bd > 0).sum()} down {(bd < 0).sum()}")
r = lab.veto_test(lambda rw: (rw["w_vwap_side_with"] == False), books=["lvl_trail_re"])  # noqa: E712
