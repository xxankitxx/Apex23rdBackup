"""s04: read s03_results.json and print the day-by-day differences and owners of the variants (no new runs)."""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "s03_results.json")))
days = sorted(next(iter(R.values()))["by_day"])
print(f"{'variant':52s}" + "".join(f"{d[5:]:>7s}" for d in days) + "   sum  ex-best-diff-day")
for k, v in R.items():
    dd = v["diff_by_day"]
    vals = [dd[d] for d in days]
    print(f"{k[:52]:52s}" + "".join(f"{x:+7.0f}" for x in vals) + f" {sum(vals):+6.0f} {sum(vals) - max(vals):+6.0f}")
add = [k for k in R if k.startswith("V") and "veto on" not in k and "c20 veto" not in k and "pure" not in k and "placebo" not in k]
diffs = [R[k]["diff"] for k in add]
print(f"\n{len(add)} additive variants (mode add / addveto): diff vs baseline min {min(diffs):+.0f}, median {statistics.median(diffs):+.0f}, max {max(diffs):+.0f}; "
      f"above zero: {sum(d > 0 for d in diffs)}; with more days better than worse: {sum(R[k]['better'] > R[k]['worse'] for k in add)}")
for k in ("V01 PRIMARY S1/T1/book/add", "V cells S4('exp', 'tod', 'er')/T1/book/add", "V cells S2('exp', 'er')/T1/book/add", "V mode addveto (c20 refused where it FAILS)"):
    v = R[k]
    print(f"\n{k}: non-c20 trades {v['non_c20_trades']} on {v['non_c20_days']} days, winners {v['non_c20_winners']}, sum of their ret {v['non_c20_sum_ret']:+.1f} %")
    print("  owners:", dict(sorted(v["owners"].items(), key=lambda kv: -kv[1])))
