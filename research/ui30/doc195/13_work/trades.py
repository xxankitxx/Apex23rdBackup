import json,sys
for d in ("2026-12-23","2026-12-24"):
    j=json.load(open(f"D:/ApexOptions/data/paper/{d}.json",encoding="utf-8"))
    b=j.get("conductor") or {}
    for t in b.get("trades",[]):
        print(d,t.get("src"),t["key"],t.get("time_in"),"->",t.get("time_out"),t["entry"],t["exit"],t.get("reason"),t.get("trigger_t"),t["t_in"],t["t_out"],t["qty"])
