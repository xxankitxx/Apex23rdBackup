"""s12: the yielding guest by PART and by book, with controls.
 A. normal days only (the spot pullback; plus the filler for the *_fill books), every t28 / lvl / edge book.
 B. expiry days only (the 12-min retest), every book.
 C. controls: the engine's own control books (random_entry, futures_only, premium_momentum) and the parents of the
    family (spot_pb45, spot_dual, spot_dual_rg, spot_dual_lvl) as yielding guests. If a random entry looks as good as
    the pullback here, the result is the arbitration's artefact, not the entry's merit."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, is_expiry
import ysim
import pandas as pd

pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()
bt = lab.books_table()
books = bt[bt.family.isin(["t28", "lvl", "edge"])].book.tolist()
NORMAL = lambda trig, t, w, taken, g: not is_expiry(t)          # noqa: E731
EXPIRY = lambda trig, t, w, taken, g: is_expiry(t)              # noqa: E731
PB = lambda trig, t, w, taken, g: t.get("ep_type") == "SPOT-PULLBACK"   # noqa: E731
COLS = ["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "g_n", "g_days", "g_win", "g_sum", "g_mean", "g_cut", "g_days+", "g_days-", "d_last5"]


def block(title, names, cond, tag):
    rows, det = [], {}
    for b in names:
        res, info = ysim.run([b], cond=cond, base=base)
        r, c = ysim.line(b, res, base, info)
        rows.append(r); det[b] = c
    out = pd.DataFrame(rows).sort_values("diff", ascending=False)
    print(f"\n=== {title} ===")
    print(out[COLS].to_string(index=False))
    out.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a12_t28\s12_{tag}.csv", index=False)
    for b in out.variant:
        print(f"   {b:18s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in det[b]["by_day"].items() if abs(v) > 1e-9))
    return out


a = block("A. NORMAL days only, yielding guest", books, NORMAL, "normal")
a2 = block("A2. PULLBACK trades only (no filler), yielding guest", [b for b in books if b != "edge_breakout"], PB, "pullback")
b = block("B. EXPIRY days only, yielding guest", books, EXPIRY, "expiry")
ctl = ["random_entry", "futures_only", "premium_momentum", "spot_pb45", "spot_dual", "spot_dual_rg", "spot_dual_lvl"]
c = block("C. controls and parents, NORMAL days only, yielding guest", ctl, NORMAL, "controls_normal")
c2 = block("C2. controls and parents, EXPIRY days only, yielding guest", ctl, EXPIRY, "controls_expiry")
