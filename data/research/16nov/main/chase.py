"""a04's chase check on the candidate's filler: no filler entry after a one-way five-minute run. Discovery only."""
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
for cut in (0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.80):
    def f(trig, m, t, taken, books, cut=cut):
        v = w_of(t).get("with_vol_share300")
        if v is not None and v > cut:
            return "chase"
        return admit_vwap(trig, m, t, taken, books)
    r = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=f, takeover=True, extra=X)
    row(f"filler: VWAP side and not after a one-way run (> {cut})", r, cand)
    if cut == 0.69:
        print("       day diffs", [(d[5:], round(r[d]['ret_day_pct'] - cand[d]['ret_day_pct'], 1)) for d in sorted(r) if abs(r[d]['ret_day_pct'] - cand[d]['ret_day_pct']) > 0.05])
