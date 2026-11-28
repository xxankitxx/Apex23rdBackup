"""a14's fade in range mode, and a few more, as a second filler on top of the candidate (discovery only)."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from combo import ts_extra
from cand import admit_main, admit_vwap, SIB
from fill2 import row, w_of
warnings.filterwarnings("ignore")
B = lab.books_by_day(); X = ts_extra(B)
T1 = ["st15_c20_9y"] + SIB
cand = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
row("candidate", cand, cand)
def mk(names, rule):
    def f(trig, m, t, taken, books):
        return rule(w_of(t)) if m["book"] in names else admit_vwap(trig, m, t, taken, books)
    return f
for label, names, rule in (
        ("n02_ctl_mr in range mode (a14 A)", ["n02_ctl_mr"], lambda w: None if w.get("range_on") is True else "x"),
        ("n02_ctl_mr, rv5 < 10 (a14 D)", ["n02_ctl_mr"], lambda w: None if (w.get("rv5") is not None and w["rv5"] < 10.0) else "x"),
        ("p02_top1, no condition (a14 B)", ["p02_top1"], lambda w: None),
        ("n02_relax after 13:30 (a14 C)", ["n02_relax"], lambda w: None if (w.get("mins_open") or 0) >= 255 else "x")):
    for order, t2 in (("behind", ["lvl_trail_re"] + names), ("ahead", names + ["lvl_trail_re"])):
        r = sim2.run(tier1=T1, tier2=t2, admit1=admit_main, admit2=mk(names, rule), takeover=True, extra=X)
        row(f"+ {label}, {order}", r, cand)
        if order == "behind":
            add = [t for x in r.values() for t in x["trades"] if t["src"] in names]
            tk = sum(1 for t in add if str(t.get("reason", "")).startswith("TAKEOVER"))
            print(f"       its trades {len(add)}, winners {sum(t['pnl_rs'] > 0 for t in add)}, sum {sum(t['ret_pct'] for t in add):+.1f} %, handed over {tk}; "
                  f"day diffs {[(d[5:], round(r[d]['ret_day_pct'] - cand[d]['ret_day_pct'], 1)) for d in sorted(r) if abs(r[d]['ret_day_pct'] - cand[d]['ret_day_pct']) > 0.05]}")
