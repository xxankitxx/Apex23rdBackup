"""s17: the numbers quoted in REPORT.md and in the structured answer, from lab's own functions, in one place.
For each rule: lab.veto_test on c20_9y (own trades, 5,000 shuffles) and on each pool sibling, lab.account with the veto
on every pool book, lab.compare against the baseline, and which baseline-account trades are refused."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import admit_veto, lab
import pandas as pd

base = lab.account()
bs = lab.summary(base)
days = sorted(base)
print(f"baseline: sum {bs['sum_pct']}, without best day {bs['sum_without_best_day']}, days up {bs['days_up']}, trades {bs['trades']}, "
      f"winners {bs['winners']}, losers {bs['losers']}")

RULES = [("ep_n_cross < 8", lambda w: w["ep_n_cross"] < 8, lambda r: r["w_ep_n_cross"] < 8),
         ("breadth900_dir < 0.5 and hw_at_ext30 < 0.05", lambda w: w["breadth900_dir"] < 0.5 and w["hw_at_ext30"] < 0.05,
          lambda r: (r["w_breadth900_dir"] < 0.5) and (r["w_hw_at_ext30"] < 0.05)),
         ("fn300 < 0", lambda w: w["fn300"] < 0, lambda r: r["w_fn300"] < 0)]
for name, wf, rf in RULES:
    print("\n==========", name)
    for b in lab.LIVE_POOL:
        lab.veto_test(rf, books=[b])
    r = lab.account(admit=admit_veto(wf))
    s = lab.summary(r, show=True)
    c = lab.compare(r, base)
    # baseline account trades whose trigger the veto refuses
    ref = []
    for d in days:
        kept = {round(x["trigger_t"], 2) for x in r[d]["trades"]}
        blocked_log = {round(e["t"], 2) for e in r[d]["log"] if e["event"] == "rule_block"}
        for x in base[d]["trades"]:
            if round(x["trigger_t"], 2) in blocked_log:
                ref.append({"day": d, "ret": x["ret_pct"], "src": x["src"]})
    ref = pd.DataFrame(ref)
    print(f"  baseline account trades refused: {len(ref)} on {ref.day.nunique()} days; {int((ref.ret <= 0).sum())} losers, "
          f"{int((ref.ret > 0).sum())} winners; sum of their returns {ref.ret.sum():+.1f} %, mean {ref.ret.mean():+.2f} %")
    print(f"  account: trades {bs['trades']} -> {s['trades']}, winners {bs['winners']} -> {s['winners']}, losers {bs['losers']} -> {s['losers']}; "
          f"sum {bs['sum_pct']} -> {s['sum_pct']}; without best day {bs['sum_without_best_day']} -> {s['sum_without_best_day']}; "
          f"last five sessions {sum(base[d]['ret_day_pct'] for d in days[-5:]):+.1f} -> {sum(r[d]['ret_day_pct'] for d in days[-5:]):+.1f}")

print("\n========== R-019 / R-020 with lab.veto_test")
lab.veto_test(lambda r: r["w_agree_same"] < 7, books=["c20_9y"])
lab.veto_test(lambda r: r["w_agree_same"] < 6, books=["c20_9s"])
