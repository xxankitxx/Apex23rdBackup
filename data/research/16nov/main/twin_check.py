"""The engine's offline twin (account_sim) against sim2 for a pool with a second filler: the numbers must agree."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
sys.argv = [sys.argv[0]]
import lab, judge_sealed as J
from fill2 import RULES
warnings.filterwarnings("ignore")
B = lab.books_by_day()
new = J.offline(B, "2026-11-17")
print("new pool, twin:", round(sum(r["ret_day_pct"] for r in new.values()), 1), "(sim2 said +1509.7)")
for label in ("quiet retest near expiry (a11 P2)", "orbfade, account idle 30 min (a13)", "thrust books, account idle 60 min (a13)"):
    names, rule = RULES[label]
    extra = [{"book": b, "rule": None, "standing": "low", "tier": 2, "ret_per_trade": 0.0, "from": "2026-01-01"} for b in names]
    adm = lambda trig, m, t, taken, books, names=names, rule=rule: rule(trig, m, t, taken, books) if m["book"] in names else None
    r = J.offline(B, "2026-11-17", extra_members=extra, admit=adm)
    print(f"+ {label}: twin {sum(x['ret_day_pct'] for x in r.values()):+.1f}, diff {sum(r[d]['ret_day_pct'] - new[d]['ret_day_pct'] for d in r):+.1f}")
