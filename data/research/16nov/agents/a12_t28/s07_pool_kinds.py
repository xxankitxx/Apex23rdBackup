"""s07: the account effect of each distinct BEHAVIOUR, admitted on its own (c20 pool + one book, only one kind of its
trades), with the decomposition: what the admitted trades made themselves, which c20 trades they displaced."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, is_expiry
import pandas as pd

pd.set_option("display.width", 280); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
base = lab.account()
lab.summary(base, show=True)

KIND = {
    "all": lambda trig, t, w, taken: True,
    "expiry-day retest only": lambda trig, t, w, taken: is_expiry(t),
    "normal days only": lambda trig, t, w, taken: not is_expiry(t),
    "pullback only": lambda trig, t, w, taken: t.get("ep_type") == "SPOT-PULLBACK",
    "filler only": lambda trig, t, w, taken: t.get("ep_type") == "SPOT-RETEST-FILL",
}
BOOKS = ["lvl_trail_re", "lvl_trail", "lvl_trail_rx_be", "t28_gap", "t28_dur20", "t28_ts", "t28_tt8", "t28_mh15", "t28_st20", "t28_ivfall", "t28_req", "t28_nohigh",
         "t28_bidpile", "t28_fill", "t28_fwd", "edge_gate_trail", "edge_bracket_only", "edge_breakout"]
rows = []
detail = {}
for b in BOOKS:
    for kn, cond in KIND.items():
        if kn == "filler only" and b != "t28_fill":
            continue
        if kn == "pullback only" and b == "edge_breakout":
            continue
        res = lab.account(members=lab.LIVE_POOL + [b], admit=gate_for([b], cond))
        r, c = row(f"{b} | {kn}", res, base, [b])
        rows.append(r)
        detail[(b, kn)] = c["by_day"]
out = pd.DataFrame(rows)
print(out.to_string(index=False))
out.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s07_pool_kinds.csv", index=False)
print("\nday-by-day difference to the live account:")
for (b, kn), bd in detail.items():
    if kn in ("expiry-day retest only", "pullback only", "filler only") or b == "edge_breakout":
        print(f"{b:18s} {kn:24s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in bd.items() if abs(v) > 1e-9))
