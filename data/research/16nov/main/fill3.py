"""More second-filler checks on top of the candidate (discovery only)."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from combo import ts_extra
from cand import admit_main, admit_vwap, SIB
from fill2 import row, w_of, idle_min, RULES
warnings.filterwarnings("ignore")
B = lab.books_by_day(); X = ts_extra(B)
T1 = ["st15_c20_9y"] + SIB
cand = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
row("candidate", cand, cand)
def show(label, t2, admit2):
    r = sim2.run(tier1=T1, tier2=t2, admit1=admit_main, admit2=admit2, takeover=True, extra=X)
    row(label, r, cand)
    print("        day diffs", [(d[5:], round(r[d]['ret_day_pct'] - cand[d]['ret_day_pct'], 1)) for d in sorted(r) if abs(r[d]['ret_day_pct'] - cand[d]['ret_day_pct']) > 0.05])
    return r
show("+ t28_fill VWAP side behind lvl_trail_re", ["lvl_trail_re", "t28_fill"], admit_vwap)
show("t28_fill VWAP side INSTEAD of lvl_trail_re", ["t28_fill"], admit_vwap)
qn, qr = RULES["quiet retest near expiry (a11 P2)"]
on, orr = RULES["orbfade, account idle 30 min (a13)"]
def three(trig, m, t, taken, books):
    if m["book"] in qn: return qr(trig, m, t, taken, books)
    if m["book"] in on: return orr(trig, m, t, taken, books)
    return admit_vwap(trig, m, t, taken, books)
show("+ quiet retest near expiry + orbfade idle 30 (both behind)", ["lvl_trail_re"] + qn + on, three)
def q_vwap(trig, m, t, taken, books):
    if m["book"] in qn: return qr(trig, m, t, taken, books) or admit_vwap(trig, m, t, taken, books)
    return admit_vwap(trig, m, t, taken, books)
show("+ quiet retest near expiry AND on the VWAP side", ["lvl_trail_re"] + qn, q_vwap)
def q_d1(trig, m, t, taken, books):
    if m["book"] in qn:
        w = w_of(t); return None if (w.get("rv_ratio") is not None and w["rv_ratio"] < 1.0 and w.get("day_before_expiry")) else "x"
    return admit_vwap(trig, m, t, taken, books)
show("+ quiet retest on the session before expiry only", ["lvl_trail_re"] + qn, q_d1)
