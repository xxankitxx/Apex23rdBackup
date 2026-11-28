"""The candidate system, assembled from the agents' findings and my own tests (discovery sessions only).
main  = the stall twin leads; the four siblings trade on normal days only (a08: on expiry days they re-take what the
        leader's own veto refused)
fill  = one book of the t28 / lvl family, admitted only with the futures on the trade's side of VWAP (a10)
take-over on."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from combo import ts_extra
warnings.filterwarnings("ignore")
B = lab.books_by_day(); X = ts_extra(B)
SIB = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]

def admit_main(trig, m, t, taken, books):
    if m["book"] in SIB and (t.get("weather_trig") or {}).get("expiry_day"):
        return "sibling: normal days only"
    return None

def admit_vwap(trig, m, t, taken, books):
    return None if (t.get("weather_trig") or {}).get("vwap_side_with") is True else "futures not on the trade's side of VWAP"

def row(label, r, base):
    s = lab.summary(r); c = lab.compare(r, base, n_perm=4000, show=False)
    tk = sum(x["counts"].get("takeover", 0) for x in r.values())
    print(f"{label:58} sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} p {c['p_signflip']:.3f} wo_best {s['sum_without_best_day']:+7.1f} E {s['expiry_sum']:+7.1f} N {s['normal_sum']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} worst {s['worst_day']:+6.1f} tr {s['trades']} W {s['winners']} L {s['losers']} tk {tk}")
    return s

if __name__ == "__main__":
    base = lab.account()
    row("live account today", base, base)
    for lead in ("st15_c20_9y", "ts_c20_9y"):
        row(f"{lead[:4]} leads, siblings normal days only", sim2.run(tier1=[lead] + SIB, admit1=admit_main, extra=X), base)
        for fill in ("lvl_trail_re", "t28_fill", "t28_dur20", "t28_gap", "t28_ts", "lvl_trail_rx_be"):
            for cond, cl in ((admit_vwap, "VWAP side"), (None, "always")):
                for tk in (True, False):
                    row(f"{lead[:4]} + sibs(N) + {fill} {cl}, take-over {'on' if tk else 'off'}",
                        sim2.run(tier1=[lead] + SIB, tier2=[fill], admit1=admit_main, admit2=cond, takeover=tk, extra=X), base)
    r = sim2.run(tier1=["st15_c20_9y"] + SIB, tier2=["t28_fill"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
    print("\nst15 + sibs(N) + t28_fill VWAP side, take-over on: day by day"); sim2.summary(r); lab.compare(r, base)
    r = sim2.run(tier1=["st15_c20_9y"] + SIB, tier2=["lvl_trail_re"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
    print("\nst15 + sibs(N) + lvl_trail_re VWAP side, take-over on: day by day"); sim2.summary(r); lab.compare(r, base)
