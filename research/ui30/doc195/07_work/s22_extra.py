"""Why the corrected class writes 11 prices the shipped one does not (24 December)."""
import json
O = [json.loads(l) for l in open("s17_old.jsonl")]; N = [json.loads(l) for l in open("s17_new.jsonl")]
ok = {(e["key"], e["dir"], e["level"]) for e in O}
for e in N:
    if (e["key"], e["dir"], e["level"]) in ok: continue
    other = [(o["time"], o["dir"], o["label"], o["px"]) for o in O if o["key"] == e["key"] and o["level"] == e["level"]]
    print(e["time"], e["id"], e["names"], "at", e["px"], "made", e["made"] and int(e["made"]) - 1798083900, "| shipped wrote this price:", other or "never", "| gap", e.get("gap_s"))
