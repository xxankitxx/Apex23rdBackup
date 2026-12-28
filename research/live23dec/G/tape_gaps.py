"""Read-only: per tape, silent stretches, slow polls, stream lag and how the file ends. One tape at a time."""
import gzip, json, sys, time, zlib
from datetime import datetime, timezone, timedelta
IST = timezone(timedelta(hours=5, minutes=30))
def hms(ns): return datetime.fromtimestamp(ns / 1e9, IST).strftime("%H:%M:%S")
def scan(path):
    t0 = time.time(); n = 0; prev = None; gaps = []; back = 0; polls = {"vix": [], "chain": []}; lag = []; end = "no trailer"; last = 0
    d = path.replace("\\", "/").split("/")[-1][:10]
    lo = int(datetime.fromisoformat(d + "T09:15:00+05:30").timestamp() * 1e9); hi = lo + int(6.25 * 3600e9)
    try:
        with gzip.open(path, "rb") as f:
            for l in f:
                n += 1
                if l[6:9] == b'p",':
                    t = int(l[13:32]); last = t
                    if lo <= t < hi:
                        if prev is None: prev = lo
                        g = t - prev
                        if g > 2_000_000_000: gaps.append((round(g / 1e9, 1), hms(prev)))
                        elif g < 0: back += 1
                        prev = t
                        if n % 40 == 0:
                            r = json.loads(l)["d"]
                            if isinstance(r, list) and len(r) == 23:
                                try: lag.append(t / 1e9 - float(r[21]))
                                except (TypeError, ValueError): pass
                    continue
                r = json.loads(l)
                if r["k"] in polls and lo <= r["t"] < hi: polls[r["k"]].append(r["t"])
                if r["k"] == "meta" and r["d"].get("end"): end = f"clean, dropped {r['d']['dropped']}, lines {r['d']['lines']}"
    except (EOFError, zlib.error, OSError, ValueError) as e:
        end = f"cut off ({type(e).__name__})"
    if prev and last < hi: pass
    def pg(v): return (len(v), round(max((b - a for a, b in zip(v, v[1:])), default=0) / 1e9))
    lag = sorted(x for x in lag if x < 60)
    q = lambda p: round(lag[int(p * (len(lag) - 1))], 2) if lag else None
    print(path[-22:], "lines", n, "| last packet", hms(last) if last else None, "|", end, "| gaps>2s", len(gaps), sorted(gaps, reverse=True)[:6],
          "| vix n,max s", pg(polls["vix"]), "| chain", pg(polls["chain"]), "| age of last trade p50/p90", q(.5), q(.9), "| out of order", back, "| took", round(time.time() - t0), flush=True)
for p in sys.argv[1:]: scan(p)
