"""The filler's clock (a07: 10:15-13:30; a12: 11:00-13:30), on top of the candidate. Discovery sessions only."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from combo import ts_extra
from cand import admit_main, admit_vwap, SIB
from fill2 import row, w_of
warnings.filterwarnings("ignore")
B = lab.books_by_day(); X = ts_extra(B)
T1 = ["st15_c20_9y"] + SIB

def win(a, b, expiry_only=False, vwap=True):
    def f(trig, m, t, taken, books):
        w = w_of(t)
        if vwap and w.get("vwap_side_with") is not True:
            return "vwap"
        if expiry_only and not w.get("expiry_day"):
            return None
        mo = w.get("mins_open")
        return None if (mo is not None and a <= mo < b) else "clock"
    return f

cand = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
main = sim2.run(tier1=T1, tier2=[], admit1=admit_main, extra=X)
row("candidate", cand, cand); row("main family alone", main, cand)
for a, b in ((105, 255), (60, 255), (105, 375), (60, 375), (45, 375), (30, 375), (0, 255), (0, 315)):
    for eo in (False, True):
        for vw in (True, False):
            r = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=win(a, b, eo, vw), takeover=True, extra=X)
            lab_ = f"filler {9 + (15 + a) // 60:02d}:{(15 + a) % 60:02d}-{9 + (15 + b) // 60:02d}:{(15 + b) % 60:02d}{' on expiry days (normal: any time)' if eo else ''}{'' if vw else ', no VWAP rule'}"
            s, c = row(lab_, r, cand)
            if (a, b) in ((105, 255), (60, 255)) and vw:
                print("       day diffs", [(d[5:], round(r[d]['ret_day_pct'] - cand[d]['ret_day_pct'], 1)) for d in sorted(r) if abs(r[d]['ret_day_pct'] - cand[d]['ret_day_pct']) > 0.05])
