"""s08: when a guest book is admitted, which c20 trades does the account lose, and to which guest trade?
For each displaced c20 trade: the guest trade that held the account, how long before the c20 trigger it had fired,
whether it was the same side, and both results."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, sod
import pandas as pd

pd.set_option("display.width", 280); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
base = lab.account()


def hm(ts):
    s = int(sod(ts)); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


for guest in ["lvl_trail_re", "t28_dur20", "t28_fill", "edge_breakout"]:
    new = lab.account(members=lab.LIVE_POOL + [guest])
    rows = []
    for d in sorted(new):
        nk = {(t["src"], round(t["t_in"])) for t in new[d]["trades"]}
        gt = [t for t in new[d]["trades"] if t["src"] == guest]
        for t in base[d]["trades"]:
            if (t["src"], round(t["t_in"])) in nk:
                continue
            trig = t["trigger_t"]
            occ = [g for g in gt if g["trigger_t"] <= trig < g["t_out"]]
            g = occ[0] if occ else None
            rows.append({"day": d[5:], "c20": t["src"], "c20_trig": hm(trig), "c20_rr": t["rr"], "c20_ret": round(t["ret_pct"], 1),
                         "guest_trig": hm(g["trigger_t"]) if g else None, "lead_s": round(trig - g["trigger_t"]) if g else None,
                         "guest_rr": g["rr"] if g else None, "guest_ret": round(g["ret_pct"], 1) if g else None,
                         "guest_out": hm(g["t_out"]) if g else None, "guest_why": (g.get("why") or "")[:40] if g else "(knock-on: not occupied by the guest)",
                         "guest_exit": (g.get("reason") or "")[:28] if g else None})
    o = pd.DataFrame(rows)
    print(f"\n=== guest {guest}: {len(o)} c20 trades lost, their sum {o.c20_ret.sum():+.1f} %; the guest trades that held the account made "
          f"{o.drop_duplicates(['day', 'guest_trig']).guest_ret.sum():+.1f} %; same side {int((o.c20_rr == o.guest_rr).sum())} of {int(o.guest_rr.notna().sum())}")
    print(o.to_string(index=False))
    if len(o):
        print("lead time of the guest's trigger before the lost c20 trigger (s): median", o.lead_s.median(), " <=300 s:", int((o.lead_s <= 300).sum()),
              " <=900 s:", int((o.lead_s <= 900).sum()))
