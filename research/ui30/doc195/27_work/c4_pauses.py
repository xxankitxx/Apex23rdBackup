# agent 09: the data guard's "feed silent" pauses by minute of the hour, from the engine's own event files.
import hdr; from hdr import *
from collections import Counter,defaultdict
D=defaultdict(set);days=set();kinds=Counter()
for f in sorted(glob.glob(R+"data/paper/events_2026-*.jsonl")):
    day=f[-16:-6];live=False
    for l in open(f,encoding="utf-8",errors="replace"):
        if '"t"' not in l: continue
        try:e=json.loads(l)
        except Exception:continue
        t=str(e.get("t") or "")
        if "09:20"<=t[:5]<"15:30": live=True
        if e.get("k")=="GAP" and "data gap" in str(e.get("x")) and "09:16"<=t[:5]<"15:30":
            x=str(e["x"]);kinds["silent" if "silent" in x else "stale" if "stale" in x else "other"]+=1
            if "silent" in x: D[day].add(t[:5])
    if live: days.add(day)
n=sum(len(v) for v in D.values());q=Counter(m[3:] for v in D.values() for m in v)
at=[d for d,v in D.items() if any(m[3:]=="45" for m in v)]
print("days",len(days),"kinds",dict(kinds),"| feed silent, once a day and minute",n,"| at :45",q["45"],"on",len(at),"days | next",q.most_common(6))
h=Counter(m[:2] for v in D.values() for m in v if m[3:]=="45");print("hours of the :45 pauses",sorted(h.items()))
quarter=sum(q[k] for k in("00","15","30","45"));print("at :00",q["00"],":15",q["15"],":30",q["30"],"| other minutes",n-quarter)
for d in("2026-12-21","2026-12-22","2026-12-23","2026-12-24"):print(d,sorted(D.get(d,[])))
