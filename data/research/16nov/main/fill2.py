"""A second way to trade behind the candidate of 16 Nov (docs/65 section 4): the agents' own proposals, each exactly
as its agent defined it, run in the two-tier account with take-over. Discovery sessions only.
    candidate = st15 leads, siblings on normal days only; lvl_trail_re on the VWAP side as the filler; take-over on."""
import sys, warnings
from datetime import datetime
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from apex import config
from combo import ts_extra
from cand import admit_main, admit_vwap, SIB
warnings.filterwarnings("ignore")
B = lab.books_by_day(); X = ts_extra(B)
T1 = ["st15_c20_9y"] + SIB


def w_of(t):
    return t.get("weather_trig") or {}


def open_s(trig):
    d = datetime.fromtimestamp(trig, config.IST)
    return d.replace(hour=9, minute=15, second=0, microsecond=0).timestamp()


def idle_min(trig, taken):
    return (trig - (float(taken[-1]["t_out"]) if taken else open_s(trig))) / 60.0


RULES = {
    "quiet retest near expiry (a11 P2)": (["spot_dc12_t12"], lambda trig, m, t, taken, books: None if (
        w_of(t).get("rv_ratio") is not None and w_of(t)["rv_ratio"] < 1.0 and (w_of(t).get("dte") == 0 or w_of(t).get("day_before_expiry"))) else "x"),
    "quiet retest every day (a11 P1)": (["spot_dc12_t12"], lambda trig, m, t, taken, books: None if (
        w_of(t).get("rv_ratio") is not None and w_of(t)["rv_ratio"] < 1.0) else "x"),
    "quiet retest on expiry days only": (["spot_dc12_t12"], lambda trig, m, t, taken, books: None if (
        w_of(t).get("rv_ratio") is not None and w_of(t)["rv_ratio"] < 1.0 and w_of(t).get("dte") == 0) else "x"),
    "thrust books, account idle 60 min (a13)": (["thr_sis", "thr_hw"], lambda trig, m, t, taken, books: None if idle_min(trig, taken) >= 60 else "x"),
    "orbfade, account idle 30 min (a13)": (["orbfade"], lambda trig, m, t, taken, books: None if idle_min(trig, taken) >= 30 else "x"),
    "spot_pb45 10:15-13:30 (a07 P3)": (["spot_pb45"], lambda trig, m, t, taken, books: None if 60 <= (w_of(t).get("mins_open") or -1) < 255 else "x"),
    "t28_fill 10:15-13:30 (a07 P2)": (["t28_fill"], lambda trig, m, t, taken, books: None if 60 <= (w_of(t).get("mins_open") or -1) < 255 else "x"),
}


def both(first, second, rule2, names2):
    def admit2(trig, m, t, taken, books):
        if m["book"] in names2:
            return rule2(trig, m, t, taken, books)
        return admit_vwap(trig, m, t, taken, books)
    return admit2


def row(label, r, base):
    s = lab.summary(r, show=False); c = lab.compare(r, base, n_perm=2000, show=False)
    tr = [t for x in r.values() for t in x["trades"]]
    print(f"{label:62} sum {s['sum_pct']:+8.1f} vs cand {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} wo_best {s['sum_without_best_day']:+7.1f} "
          f"worst {min(x['ret_day_pct'] for x in r.values()):+6.1f} n {len(tr)} W {sum(t['pnl_rs'] > 0 for t in tr)} L {sum(t['pnl_rs'] < 0 for t in tr)}")
    return s, c


if __name__ == "__main__":
    live = lab.account()
    cand = sim2.run(tier1=T1, tier2=["lvl_trail_re"], admit1=admit_main, admit2=admit_vwap, takeover=True, extra=X)
    row("candidate (against itself)", cand, cand)
    row("live account until 16 Nov", live, cand)
    for label, (names, rule) in RULES.items():
        for order, t2 in (("behind", ["lvl_trail_re"] + names), ("ahead", names + ["lvl_trail_re"])):
            r = sim2.run(tier1=T1, tier2=t2, admit1=admit_main, admit2=both(None, None, rule, names), takeover=True, extra=X)
            s, c = row(f"+ {label}, {order} the filler", r, cand)
            if order == "behind":
                add = [t for x in r.values() for t in x["trades"] if t["src"] in names]
                days = sorted({datetime.fromtimestamp(t["t_in"], config.IST).strftime("%m-%d") for t in add})
                print(f"{'':6}its trades in the account: {len(add)}, winners {sum(t['pnl_rs'] > 0 for t in add)}, sum {sum(t['ret_pct'] for t in add):+.1f} %, "
                      f"days {days}; day diffs {[(d[5:], round(r[d]['ret_day_pct'] - cand[d]['ret_day_pct'], 1)) for d in sorted(r) if abs(r[d]['ret_day_pct'] - cand[d]['ret_day_pct']) > 0.05]}")
