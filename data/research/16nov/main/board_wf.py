"""The owner's design as a filler gate, with take-over (main session).

Main family: ts_c20_9y alone (tier 1, always). Fillers (tier 2): a list of candidates, each admitted for a trigger only
if ITS OWN trades in the trigger's scenario cell pass a fixed test on other days:
    walk-forward  only days BEFORE the day traded (how it would have run live; the first days have no history)
    leave-one-out every OTHER discovery day (tests the early days too, including the two big trend days)
Cells: (expiry day or not) x (morning to 11:00 / midday to 13:30 / afternoon)."""
import statistics
import sys
import warnings

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab  # noqa: E402
import sim2  # noqa: E402
from combo import ts_extra  # noqa: E402

warnings.filterwarnings("ignore")
B = lab.books_by_day()
DAYS = sorted(B)
X = ts_extra(B)
WIDE = ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "spot_dc12_t12_1130", "p02_top1", "orbfade", "edge_bracket_only", "n02_relax",
        "spot_ft_prem10", "spot_dual", "fade20", "fade60", "t28_st20"]


def phase(t):
    s = (t["t_in"] + 19800) % 86400
    return "am" if s < 11 * 3600 else ("mid" if s < 13.5 * 3600 else "pm")


def cell(day, t, kind):
    e = "E" if day in lab.EXPIRY else "N"
    return {"exp_phase": e + phase(t), "exp": e, "phase": phase(t), "all": "all"}[kind]


def records(cands, use_days, kind):
    out = {b: {} for b in cands}
    for d in use_days:
        for b in cands:
            for t in B[d].get(b, {}).get("trades") or []:
                out[b].setdefault(cell(d, t, kind), []).append((d, t["ret_pct"]))
    return out


def passes(rows, n_min=5, d_min=3):
    if len(rows) < n_min or len({d for d, _ in rows}) < d_min:
        return False
    r = [x for _, x in rows]
    return statistics.mean(r) > 0 and (sum(r) - max(r)) > 0


def run(cands, mode="wf", kind="exp_phase", n_min=5, d_min=3, takeover=True):
    res = {}
    for day in DAYS:
        use = [d for d in DAYS if (d < day if mode == "wf" else d != day)]
        rec = records(cands, use, kind)

        def admit2(trig, m, t, taken, books, rec=rec, day=day):
            return None if passes(rec[m["book"]].get(cell(day, t, kind), []), n_min, d_min) else "no positive record in this scenario"
        res.update(sim2.run(tier1=["ts_c20_9y"], tier2=cands, admit2=admit2, takeover=takeover, days=[day], extra=X))
    return res


def show(label, r, base):
    s = lab.summary(r)
    c = lab.compare(r, base, n_perm=4000, show=False)
    own = sorted(s["owners"].items(), key=lambda kv: -kv[1])
    print(f"{label:62} sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} wo_best {s['sum_without_best_day']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} "
          f"worst {s['worst_day']:+6.1f} trades {s['trades']} W {s['winners']} L {s['losers']} | {' '.join(f'{k}:{v}' for k, v in own[:6])}")
    return s


if __name__ == "__main__":
    base = lab.account()
    show("the live account today", base, base)
    main_only = sim2.run(tier1=["ts_c20_9y"], extra=X)
    show("main family alone (ts)", main_only, base)
    show("ts + t28_dur20 always", sim2.run(tier1=["ts_c20_9y"], tier2=["t28_dur20"], extra=X), base)
    show("ts + 13 fillers always", sim2.run(tier1=["ts_c20_9y"], tier2=WIDE, extra=X), base)
    for cands, cl in ((["t28_dur20"], "t28_dur20"), (["t28_dur20", "t28_fill"], "t28_dur20+t28_fill"), (WIDE, "13 fillers")):
        for mode in ("wf", "loo"):
            for kind in ("exp_phase", "exp", "all"):
                show(f"ts + {cl} gated, {mode}, cells {kind}", run(cands, mode, kind), base)
    print("\nday by day: ts + 13 fillers gated, leave-one-out, cells exp_phase")
    r = run(WIDE, "loo", "exp_phase")
    sim2.summary(r); lab.compare(r, base)
    print("\nday by day: ts + 13 fillers gated, walk-forward, cells exp_phase")
    r = run(WIDE, "wf", "exp_phase")
    sim2.summary(r); lab.compare(r, base)
