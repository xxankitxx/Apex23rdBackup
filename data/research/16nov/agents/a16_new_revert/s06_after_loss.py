"""s06: "the days when the pullback family is wrong", read causally by the account itself.

The reversal book is pooled behind the five c20 books, but its trade is admitted only when the account's LAST closed
trade today was a loser (a c20 pullback has just failed: the day is rotating, not trending). The c20 books are admitted
as always. Uses the trades saved by s04 (lab.play_class). Reports every entry x exit set (25 lines), no picking.
The account's earlier results are known at the trigger, so this is not look-ahead.
"""
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402

lab = R.lab


def gate(name):
    def admit(trig, m, t, taken, books):
        if m["book"] != name:
            return None
        if not taken:
            return "no earlier trade today"
        return None if taken[-1]["ret_pct"] < 0 else "the last trade won"
    return admit


if __name__ == "__main__":
    base = R.baseline()
    print("entry_exit   | gated: account diff, days better/worse, taken, winners, their sum | ungated diff (s04)")
    for which in ("A", "A8", "B", "C", "D"):
        res = pickle.load(open(os.path.join(R.HERE, f"out_s04_{which}.pkl"), "rb"))
        for n, r in res.items():
            extra = {d: {n: lab.to_sim(d, tr)} for d, tr in r.items() if tr}
            new = lab.account(members=lab.LIVE_POOL + [n], extra=extra, admit=gate(n))
            c = lab.compare(new, base, show=False)
            tk = [t for d in new for t in new[d]["trades"] if t["src"] == n]
            ung = lab.compare(lab.account(members=lab.LIVE_POOL + [n], extra=extra), base, show=False)
            by = " ".join(f"{d[5:]}:{v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05)
            print(f"{n:12s} | {c['sum_diff']:+7.1f}  {c['better']}/{c['worse']}  took {len(tk):2d} on {len({t['t_in'] // 86400 for t in tk})} days, "
                  f"{sum(t['pnl_rs'] > 0 for t in tk)} winners, sum {sum(t['ret_pct'] for t in tk):+6.1f} | {ung['sum_diff']:+7.1f} | {by}")
