"""s19: the base rate. Six photograph rules were FROZEN in the register before 9 Nov (R-002 ... R-005 on 7 Nov,
R-019 / R-020 on 9 Nov), each found the way today's rules are being found. The sessions from 9 Nov are forward
sessions for them. How did they do there, applied to every pool member as the engine applies a pool rule?"""
import numpy as np
import pandas as pd
import rt  # noqa: F401  (puts the bench on the path)
import lab
from apex.engine import rules

pd.set_option("display.width", 250)
reg = rules.register_rules()
DAYS = list(lab.DISCOVERY)
early = [d for d in DAYS if d < "2026-11-09"]
fwd = [d for d in DAYS if d >= "2026-11-09"]
base = lab.account()
bv = {d: base[d]["ret_day_pct"] for d in DAYS}
bn = {d: base[d]["n"] for d in DAYS}
print("today's account: first 8 sessions", round(sum(bv[d] for d in early), 1), " the 5 sessions from 9 Nov", round(sum(bv[d] for d in fwd), 1),
      " trades", sum(bn[d] for d in early), "/", sum(bn[d] for d in fwd))
rows = []
for rid in ("R-002", "R-003", "R-004", "R-005", "R-019", "R-020"):
    res = lab.account(members=[{"book": b, "rule": rid} for b in lab.LIVE_POOL])
    d = {x: res[x]["ret_day_pct"] - bv[x] for x in DAYS}
    tr_e = [t for x in early for t in res[x]["trades"]]; tr_f = [t for x in fwd for t in res[x]["trades"]]
    rows.append({"rule": rid, "frozen": reg[rid].get("frozen"), "what": str(reg[rid].get("condition"))[:58],
                 "first8_diff": round(sum(d[x] for x in early), 1), "first8_better": sum(d[x] > 1e-9 for x in early), "first8_worse": sum(d[x] < -1e-9 for x in early),
                 "fwd5_diff": round(sum(d[x] for x in fwd), 1), "fwd5_better": sum(d[x] > 1e-9 for x in fwd), "fwd5_worse": sum(d[x] < -1e-9 for x in fwd),
                 "fwd5_account": round(sum(res[x]["ret_day_pct"] for x in fwd), 1), "fwd5_trades": len(tr_f), "fwd5_losers": sum(1 for t in tr_f if t["pnl_rs"] < 0),
                 "fwd_by_day": " ".join(f"{x[8:]}:{d[x]:+.0f}" for x in fwd)})
print(pd.DataFrame(rows).to_string(index=False))
b_f = [t for x in fwd for t in base[x]["trades"]]
print("baseline on the 5 forward sessions: trades", len(b_f), "losers", sum(1 for t in b_f if t["pnl_rs"] < 0))
print("\nnote: the replays run tonight's code and book list, so agree_same is counted over today's older books; the rules were frozen on the live photographs of the time.")
