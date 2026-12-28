# K2-18: how often is the price of the futures before 09:15 outside the day's own high and low? Reads only the first minutes of each recorded day.
# The first packet of a day repeats the whole day before (its high and low), so day D's true range comes from the file of the next day.
import gzip, json, glob, os, re, datetime as dt
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); T = "D:/ApexOptions/data/ticks/"; out = {}
files = sorted(f for f in glob.glob(T + "2026-1*.jsonl.gz") if re.fullmatch(r"\d{4}-\d\d-\d\d\.jsonl\.gz", os.path.basename(f)))[-15:]
for f in files:
    day = os.path.basename(f)[:10]; tok = {}; pre = []; first = None; name = None; n = 0
    try:
        with gzip.open(f, "rb") as fh:
            for l in fh:
                n += 1
                if l.startswith(b'{"k":"reg"'):
                    items = json.loads(l)["d"]; fu = [i for i in items if i["kind"] == "fut" and i["sym"] == "NIFTY"]; tok = {chr(34) + str(i.get("token")) + chr(34): i for i in fu}; name = [i.get("key") for i in fu]; continue
                if not l.startswith(b'{"k":"p"') or not tok: continue
                if not any(t.encode() in l[:60] for t in tok): continue
                i = l.index(b'"t":') + 4; ns = int(l[i:l.index(b",", i)]); hm = dt.datetime.fromtimestamp(ns / 1e9, IST).strftime("%H:%M:%S")
                if hm >= "09:14:58": break
                d = json.loads(l)["d"]
                if len(d) == 23:
                    ltp, hi, lo, ltt = float(d[2]), float(d[3]), float(d[4]), d[21]
                    if first is None: first = (hm, ltp, hi, lo, ltt)
                    pre.append((hm, ltp, hi, lo))
    except (EOFError, OSError) as e: print(day, "read error", type(e).__name__)
    out[day] = (first, pre, name); print(day, name, "first", first, "| packets before 09:15:", len(pre), "| prices", sorted({p[1] for p in pre})[:1], sorted({p[1] for p in pre})[-1:])
json.dump({d: [v[0], v[1][-3:], sorted({p[1] for p in v[1]})] for d, v in out.items()}, open("work/prehigh.json", "w"))
