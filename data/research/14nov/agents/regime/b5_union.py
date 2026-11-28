"""B5: unions for the finalists (lab, found)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3_screen import L, make, go
def union(*rules):
    def r(d, typ, c, em, F):
        out = []
        for x in rules:
            out += x(d, typ, c, em, F)
        return sorted(out)
    return r
NOR, EXP_ = ("normal",), ("expiry",)
S10, S60 = [(10, 0.2)], [(60, 0.5)]
print("idea days sessions trades per_day winners per_trade day_sum t days_up worst champ pooled pooled_gain")
F2 = union(make(S10, lo=0.3, hi=9, types=NOR), make(S10, lo=0.3, hi=0.7, types=EXP_))
go("U_F2_fadecalmN_switchE", F2, "normal: S10 fade in calm; expiry: S10 switch")
go("U_F3_F2+S60switch", union(F2, make(S60, lo=0.3, hi=0.7)), "F2 + S60 switch both day types")
go("U_F4_F2+S60fadecalm", union(F2, make(S60, lo=0.3, hi=9)), "F2 + S60 fade in calm both day types")
