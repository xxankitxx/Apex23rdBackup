"""12 Dec 2026 (owner: "Yes, count them"): every time the Leader's OI-wall rule refused a buy on a taped day, and what
the refused trade made. The account's Leader (c20_9y_ts) is stepped over the recorded second rows twice, with the wall
rule ON (as live) and OFF (DMAX = 0), with open interest put in from the tick extract (research/itm5dec/out).
Fills are the fast replay's (next-second ask / bid), not live fills. Reads only; writes out/count.txt, out/count.pkl.
    py -3.13 research/oiwall12dec/count.py"""
import os, pickle, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import fastlab as FL                                   # noqa: E402
from apex.engine.council import c20_9y as Y9, c20_9y_ts as TS    # noqa: E402
OPT = os.path.join(ROOT, "research", "itm5dec", "out")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BOOK = "c20_9y_ts"
made = []
_Base = TS.Strategy


class _Keep(_Base):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        made.append(self)


def run(D, L, dmax):
    Y9.Y["DMAX"] = dmax
    TS.Strategy = _Keep
    made.clear()
    try:
        tr = FL.play(D, L, BOOK)
    finally:
        TS.Strategy = _Base
        Y9.Y["DMAX"] = 25
    return tr, list(made[-1].y_vetoes or [])


def main():
    rows, log = [], []
    for day in FL.days():
        p = os.path.join(OPT, f"opt_{day}.npz")
        D = FL.load_day(day)
        if D is None:
            log.append(f"{day}  no second table"); continue
        L = FL.live_day(D)
        if L.dte0:
            log.append(f"{day}  expiry day: rule is off"); continue
        if not os.path.exists(p):
            log.append(f"{day}  NO open-interest extract: not counted"); continue
        z = np.load(p)
        if list(z["K"]) != [int(k) for k in D["K"]]:
            log.append(f"{day}  open-interest strikes differ: not counted"); continue
        for j, k in enumerate(D["K"]):
            for c, rr in ((0, "CE"), (1, "PE")):
                L.oi[:, L.col[(int(k), rr)]] = FL._ffill0(z["oi"][:, j, c])
        on, v_on = run(D, L, 25)
        off, _ = run(D, L, 0)
        walls = [v for v in v_on if v[3] == "oi_wall"]
        rows.append(dict(day=day, on=on, off=off, walls=walls, iv=[v for v in v_on if v[3] == "iv_rich"]))
        log.append(f"{day}  wall refusals {len(walls)}  trades on {len(on)} ({sum(t['ret'] for t in on):+.1f} %)  off {len(off)} ({sum(t['ret'] for t in off):+.1f} %)")
        print(log[-1], flush=True)
    pickle.dump(rows, open(os.path.join(OUT, "count.pkl"), "wb"))
    out = list(log) + [""]
    nref = 0; matched = []
    for r in rows:
        seen = set()
        for (_, i, side, _) in r["walls"]:
            nref += 1
            m = next((t for t in r["off"] if t["side"] == side and 0 <= t["i_in"] - i <= 2 and t["i_in"] not in seen), None)
            if m:
                seen.add(m["i_in"]); matched.append((r["day"], m))
                out.append(f"  {r['day']} {FL.hm(i)} {side}  refused -> without the rule: {m['K']:.0f} {side} in {m['t_in']} out {m['t_out']}  {m['ret']:+.1f} %  ({m['why']})")
            else:
                out.append(f"  {r['day']} {FL.hm(i)} {side}  refused (repeat of a signal already refused, or no fill without the rule)")
    won = [m for _, m in matched if m["ret"] > 0]
    out += ["", f"days counted {len(rows)}; refusal seconds {nref}; distinct refused trades {len(matched)}: {len(matched) - len(won)} lost, {len(won)} won; sum {sum(m['ret'] for _, m in matched):+.1f} %",
            f"all trades, rule ON : {sum(len(r['on']) for r in rows)} trades, {sum(1 for r in rows for t in r['on'] if t['ret'] <= 0)} losers, sum {sum(t['ret'] for r in rows for t in r['on']):+.1f} %",
            f"all trades, rule OFF: {sum(len(r['off']) for r in rows)} trades, {sum(1 for r in rows for t in r['off'] if t['ret'] <= 0)} losers, sum {sum(t['ret'] for r in rows for t in r['off']):+.1f} %",
            f"days where the two runs differ: {sum(1 for r in rows if [(t['i_in'], t['i_out']) for t in r['on']] != [(t['i_in'], t['i_out']) for t in r['off']])}"]
    open(os.path.join(OUT, "count.txt"), "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out[len(log):]))


if __name__ == "__main__":
    main()
