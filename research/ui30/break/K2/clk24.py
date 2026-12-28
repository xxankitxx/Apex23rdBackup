# receive time minus exchange time of the Nifty index through 24 December, per 15 minutes, from the day's own recording (read only)
import gzip, sys, datetime as dt
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); out = {}
for f in ("D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz", "D:/ApexOptions/data/ticks/2026-12-24.p2.jsonl.gz"):
    try:
        with gzip.open(f, "rb") as fh:
            for l in fh:
                if b'"4.1!NIFTY 50"' not in l[:60]: continue
                i = l.index(b'"t":') + 4; t = int(l[i:l.index(b",", i)]) / 1e9
                p = l.rstrip().rstrip(b"]}").split(b",")
                try: x = float(p[-2])
                except ValueError: continue
                if x < 1e9: continue
                k = (f[-11:-9], dt.datetime.fromtimestamp(t - t % 900, IST).strftime("%H:%M")); out.setdefault(k, []).append(t - x)
    except (EOFError, OSError) as e: print("ends early:", type(e).__name__)
for k in out:
    a = sorted(out[k]); print(k, len(a), "median", round(a[len(a) // 2], 2), "p5", round(a[len(a) // 20], 2), "p95", round(a[-1 - len(a) // 20], 2))
