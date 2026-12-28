"""Read-only: inside each whole-stream silence over 5 s (09:15-15:30), did a REST answer arrive? If yes, the laptop's
network was up while the broker's stream was still. Also the age of the first 50 trades after the silence (late or lost)."""
import gzip, json, sys, statistics as st
from datetime import datetime
from collections import deque
for p in sys.argv[1:]:
    d = p[:10]; lo = datetime.fromisoformat(d + "T09:15:00+05:30").timestamp(); hi = lo + 22500
    prev = None; other = deque(maxlen=20); after = None; out = []
    try:
        with gzip.open(p, "rb") as f:
            for l in f:
                if l[6:9] != b'p",':
                    r = json.loads(l); other.append((r["t"] / 1e9, r["k"])); continue
                t = int(l[13:32]) / 1e9
                if t < lo: prev = t; continue
                if t > hi: break
                if prev and t - prev > 5 and t - prev < 1000:
                    inside = [k + "@" + str(round(x - prev, 1)) for x, k in other if prev + .5 < x < t - .3]
                    after = []; out.append([datetime.fromtimestamp(prev).strftime("%H:%M:%S"), round(t - prev, 1), inside, after])
                if after is not None and len(after) < 50:
                    r = json.loads(l)["d"]
                    if len(r) in (21, 23): after.append(t - float(r[-2]))
                prev = t
    except EOFError: pass
    print(d, "silences", len(out), "with a REST answer inside", sum(bool(o[2]) for o in out), flush=True)
    for a, g, i, v in out: print("   ", a, g, "s", i, "trade age after: median", round(st.median(v), 1) if v else None, flush=True)
