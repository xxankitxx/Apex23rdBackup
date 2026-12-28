"""Slim copy of data/learning/days.jsonl (live book records) -> research/live23dec/wf_cache.json. Read-only on data/."""
import json, os, ctypes, collections
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H))
out=[]; nt=0; flags=collections.Counter()
with open(os.path.join(R,"data","learning","days.jsonl"),encoding="utf-8") as f:
    for line in f:
        try: d=json.loads(line)
        except Exception: flags["bad line"]+=1; continue
        trs=[]
        for t in d["trades"]:
            if t.get("ret_pct") is None or not t.get("time_in") or not t.get("time_out"):
                flags["trade without ret/time"]+=1; continue
            trs.append([t["time_in"],t["time_out"],float(t["ret_pct"]),t.get("net_pct"),t.get("key"),t.get("entry"),t.get("exit"),
                        t.get("reason") or "", 1 if t.get("quote_defect") else 0, 1 if t.get("gap") else 0, 1 if t.get("stale_exit") else 0])
            for k in ("quote_defect","gap","stale_exit"):
                if t.get(k): flags[k]+=1
        nt+=len(trs)
        out.append({"day":d["day"],"book":d["book"],"bf":1 if d.get("backfilled") else 0,"un":1 if d.get("unclosed") else 0,"tr":trs})
json.dump(out,open(os.path.join(H,"wf_cache.json"),"w"))
print(len(out),"rows",nt,"trades",dict(flags))
