import json, sys
from pathlib import Path
B = Path("D:/ApexOptions/data/replay/batch/fixes24dec")
def load(day, fx):
    d = json.loads((B/f"{day}_{fx}/paper/{day}.json").read_bytes()); d = d.get("books", d)
    return {n: b.get("trades", []) for n, b in d.items() if isinstance(b, dict)}
K = lambda t: (t["time_in"], t["strike"], t["rr"], t["entry"], t.get("time_out"), t.get("exit"), t.get("ret_pct"), t.get("reason"))
for day in ("2026-12-01", "2026-12-10"):
    a, b = load(day, "off"), load(day, "on"); ch = [n for n in a if list(map(K, a[n])) != list(map(K, b.get(n, [])))]
    print(f"\n===== {day}: books {len(a)}/{len(b)}, trades off {sum(map(len,a.values()))} on {sum(map(len,b.values()))}, books changed {len(ch)}: {' '.join(ch)}")
    for n in ["conductor", "apex_edge", "spot_orb45", "c20_9y", "conductor_pf", "conductor_pl"] + (ch if "-v" in sys.argv else []):
        for fx, z in (("off", a), ("on", b)):
            print(f"  {n} {fx}: " + (" | ".join(str(K(t))[:200] for t in z.get(n, [])) or "no trades"))
if "-k" in sys.argv: print(json.dumps(next(t[0] for t in a.values() if t))[:900])
