"""1 Dec: the replayed pullback entries under exits that let a +20 % trade run. Entries fixed, recorded bids.

For each of the 80 pullback trades of the replay the option's bid is known to 15:20 (build.py). An exit policy is
walked over that path. A trade held longer blocks the book's later entries: any later entry of the same book that
falls inside the new holding time is dropped (the engine holds one position). The first line re-creates the book's
own bracket from the bid path and is printed beside the replay's real result, as a check of the method.

IN-SAMPLE and the best quarter of seventeen: this only shows what the month's own paths contain. twin.py is the test.

    py -3.13 research/winners/an2.py"""
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from twin import POL, exit_of                                             # noqa: E402

OUT = os.path.join(HERE, "out")
R_FLAT_S = (15 * 60 - 555) * 60                                           # 15:00, the book's flatten


def walk(T, P):
    """T: one book's trades of one day in time order. -> list of (trade, ret %, reason, hold s)."""
    out = []; free = -1.0
    for t in T:
        if t["g"] is None:
            continue
        if t["t_in"] < free:
            continue
        i0 = int(round(t["t_in"]))
        sec_of_day = (i0 + 19800) % 86400 - 555 * 60
        n = max(R_FLAT_S - sec_of_day, 2)
        g = t["g"][1:n + 1].astype(float)
        k, why = exit_of(g, P)
        k2 = min(k + 1, len(g) - 1)                                       # the sale fills a second later
        ret = float(g[k2]) if np.isfinite(g[k2]) else float(g[k])
        out.append((t, ret, why, k2 + 1))
        free = t["t_in"] + k2 + 1
    return out


def day_sum(res):
    by = {}
    for t, r, _, _ in res:
        by[t["day"]] = by.get(t["day"], 1.0) * (1.0 + r / 100.0)
    return {d: 100.0 * (v - 1.0) for d, v in by.items()}


def main():
    src = pickle.load(open(os.path.join(OUT, "src.pkl"), "rb"))
    pb = sorted([t for t in src if t["book"] == "apex_edge"], key=lambda t: t["t_in"])
    days = sorted({t["day"] for t in src})
    lines = []
    def P_(s=""):
        print(s); lines.append(s)
    real = {}
    for t in pb:
        real[t["day"]] = real.get(t["day"], 1.0) * (1.0 + t["ret"] / 100.0)
    P_(f"pullback book in the replay: {len(pb)} trades, day sum {sum(100 * (v - 1) for v in real.values()):+.1f} (the replay's own fills)")
    base = None
    for name, P in POL.items():
        res = []
        for d in days:
            res += walk([t for t in pb if t["day"] == d], P)
        r = np.array([x[1] for x in res]); ds = day_sum(res)
        if name == "B0":
            base = ds
            same = sum(1 for t, rr, why, _ in res if abs(rr - t["ret"]) <= 2.0)
            P_(f"  check: the bid-path bracket gives the replay's result within 2 points on {same} of {len(res)} trades")
        diff = np.array([ds.get(d, 0.0) - base.get(d, 0.0) for d in days])
        tval = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))) if diff.std() > 0 else 0.0
        why = {}
        for _, _, w, _ in res:
            why[w] = why.get(w, 0) + 1
        P_(f"  {name:5s} {len(r):3d} trades, mean {r.mean():+5.2f} %, winners {100 * (r > 0).mean():4.1f} %, >= +30 %: {int((r >= 30).sum()):2d}, "
           f"best {r.max():+6.1f}, <= -8 %: {int((r <= -8).sum()):2d}, day sum {sum(ds.values()):+7.1f}, worst day {min(ds.values()):+6.1f}, "
           f"vs B0 per day {diff.mean():+.2f} (t {tval:+.1f}), up on {int((diff > 0.05).sum())} days, down on {int((diff < -0.05).sum())}; "
           + " ".join(f"{k} {v}" for k, v in sorted(why.items())))
    # the +20 % trades one by one under TR5 and TR10
    P_("\nthe trades the book sold at +20 %: what a trail from +20 % would have kept")
    P_("    day         in        sold +20 % after   TR5 result (held)      TR10 result (held)     high later that day")
    for t in pb:
        if t["reason"] != "TARGET" or t["g"] is None:
            continue
        a = walk([t], POL["TR5"])[0]; b = walk([t], POL["TR10"])[0]
        P_(f"    {t['day']}  {t['time_in']}  {t['hold_s'] / 60:5.1f} min        {a[1]:+6.1f} % ({a[3] / 60:5.1f} min)     {b[1]:+6.1f} % ({b[3] / 60:5.1f} min)     "
           f"{t['follow']['mfe_day']:+6.1f} %")
    open(os.path.join(OUT, "an2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
