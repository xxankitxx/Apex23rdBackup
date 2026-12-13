import json, os, sys, math, time
os.environ.setdefault("APEX_PORT", "8807")
from apex.engine import indpanel as IP, avwap
out = os.path.dirname(os.path.abspath(__file__))
day = "2026-12-11"
p = IP.Panel(day, spawn=False, out=os.path.join(out, "never_written.json"))
t0 = p.t_open
px = 25000.0
for i in range(0, 60 * 31 + 5):
    px += math.sin(i / 37.0) * 0.6
    p.second(t0 + i, px, 1000 + i * 3, 500, 480)
    b = p.tick(t0 + i)
    if b is not None and (b + 1) in (1, 2, 5, 30):
        t = time.time(); v = p.view_now()
        json.dump(v, open(os.path.join(out, f"view_nb{b+1}.json"), "w"), allow_nan=False)
        c = v["count"]; print("nb", b + 1, "t", v["t"], c["bull"], c["bear"], c["side"], c["off"], c["n"], "net", c["net"], "phase", (v["phase"] or {}).get("name"), "rows", len(v["rows"]), "br", len(v["breaches"]), "su", v["n_setups"], "hist", len(v["hist"]["bull"]), round(time.time() - t, 2), "s")
