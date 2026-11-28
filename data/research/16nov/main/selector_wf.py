"""A causal scenario selector, walked forward (main session's own cross-check of agent a19).

For day d, a candidate book may trade in a scenario cell only if its OWN trades in that cell on EARLIER days pass a
fixed test. The c20 pool is either always admitted (variant "keep") or held to the same test (variant "all").
Cells are coarse on purpose: (expiry day or not) x (morning / midday / afternoon)."""
import statistics
import sys
import warnings

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

warnings.filterwarnings("ignore")
B = lab.books_by_day()
DAYS = sorted(B)
CAND = ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "spot_dc12_t12_1130", "spot_ft_prem10", "p02_top1", "edge_bracket_only",
        "orbfade", "fade20", "fade60", "n02_relax", "spot_dual", "t28_ts", "t28_st20", "st15_c20_9y", "tp_c20_9y"]


def phase(t):
    s = (t["t_in"] + 19800) % 86400
    return "am" if s < 11 * 3600 else ("mid" if s < 13.5 * 3600 else "pm")


def cell(day, t, kind):
    e = "E" if day in lab.EXPIRY else "N"
    if kind == "exp":
        return e
    if kind == "exp_phase":
        return e + phase(t)
    if kind == "phase":
        return phase(t)
    return "all"


def record(book, day, kind):
    """{cell: [(day, ret)]} of the book's own trades on days before `day`."""
    out = {}
    for d in DAYS:
        if d >= day:
            break
        for t in B[d].get(book, {}).get("trades") or []:
            out.setdefault(cell(d, t, kind), []).append((d, t["ret_pct"]))
    return out


def passes(rows, n_min, d_min, need_wo_best):
    if len(rows) < n_min or len({d for d, _ in rows}) < d_min:
        return False
    r = [x for _, x in rows]
    if statistics.mean(r) <= 0:
        return False
    return (sum(r) - max(r)) > 0 if need_wo_best else True


def run(kind="exp_phase", n_min=5, d_min=3, need_wo_best=True, keep_pool=True, cand=CAND, lookback=None):
    res = {}
    for day in DAYS:
        recs = {b: record(b, day, kind) for b in cand + lab.LIVE_POOL}
        if lookback:
            keep = set(DAYS[max(0, DAYS.index(day) - lookback):DAYS.index(day)])
            recs = {b: {c: [(d, r) for d, r in rows if d in keep] for c, rows in rc.items()} for b, rc in recs.items()}

        def admit(trig, m, t, taken, books, recs=recs, day=day):
            if keep_pool and m["book"] in lab.LIVE_POOL:
                return None
            rows = recs.get(m["book"], {}).get(cell(day, t, kind), [])
            return None if passes(rows, n_min, d_min, need_wo_best) else "no positive record in this scenario"
        res[day] = lab.account(members=lab.LIVE_POOL + cand, admit=admit, days=[day])[day]
    return res


if __name__ == "__main__":
    base = lab.account()
    print("baseline:"); lab.summary(base, show=True)
    allc = lab.account(members=lab.LIVE_POOL + CAND)
    print("\nevery candidate, always:"); lab.summary(allc, show=True); lab.compare(allc, base)
    for label, kw in [("cells expiry x phase, n>=5 on >=3 days, mean>0 and >0 without best", {}),
                      ("cells expiry only", {"kind": "exp"}),
                      ("cells phase only", {"kind": "phase"}),
                      ("one cell (the book's whole record)", {"kind": "all"}),
                      ("expiry x phase, looser (n>=3, 2 days, mean>0)", {"n_min": 3, "d_min": 2, "need_wo_best": False}),
                      ("expiry x phase, stricter (n>=8, 4 days)", {"n_min": 8, "d_min": 4}),
                      ("expiry x phase, last 5 sessions only", {"lookback": 5, "n_min": 4, "d_min": 2}),
                      ("one cell, last 5 sessions only", {"kind": "all", "lookback": 5, "n_min": 5, "d_min": 3}),
                      ("expiry x phase, c20 pool held to the same test", {"keep_pool": False})]:
        r = run(**kw)
        print(f"\n{label}:"); lab.summary(r, show=True); lab.compare(r, base)
