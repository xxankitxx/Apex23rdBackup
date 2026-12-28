"""Task K step 1: raw quote and depth packets of each apex_edge / spot_orb45 live trade, from the recorded tapes.
Read-only on data/; writes only research/live23dec/K/paths/. No apex imports. Decoding as in ../exits/extract.py.
Run: py -3.13 -I research/live23dec/K/extract.py [day ...]"""
import ctypes, glob, gzip, json, os, re, sys, time, zlib
import numpy as np
try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TICKS = os.path.join(ROOT, "data", "ticks"); OUT = os.path.join(HERE, "paths")
BOOKS = ("apex_edge", "spot_orb45")
FLD = ("t_in", "time_in", "trigger_t", "trigger_ltp", "fill_delay_s", "entry", "entry_bid", "entry_ask", "exit", "exit_bid",
       "exit_ask", "t_out", "time_out", "exit_trigger_t", "reason", "key", "ret_pct")


def load():
    """{day: [trade]}: the trades of days.jsonl, with the trigger moment from data/paper/<day>.json."""
    out = {}; miss = 0
    with open(os.path.join(ROOT, "data", "learning", "days.jsonl"), encoding="utf-8") as f:
        rows = [d for d in map(json.loads, f) if d["book"] in BOOKS and "2026-11-09" <= d["day"] <= "2026-12-23"]
    for day in sorted({r["day"] for r in rows}):
        pj = json.load(open(os.path.join(ROOT, "data", "paper", day + ".json"), encoding="utf-8"))
        for r in rows:
            if r["day"] != day:
                continue
            x = pj.get(r["book"]); src = x if isinstance(x, list) else (x or {}).get("trades") or []
            for t in r["trades"]:
                m = [s for s in src if s.get("time_in") == t["time_in"] and s.get("key") == t["key"]]
                if not m:
                    miss += 1; print("no paper row", day, r["book"], t["time_in"], flush=True); continue
                out.setdefault(day, []).append(dict({k: m[0].get(k) for k in FLD}, day=day, book=r["book"]))
        out.get(day, []).sort(key=lambda t: t["t_in"])
    return out, miss


def parts(day):
    more = []
    for g in glob.glob(os.path.join(TICKS, f"{day}.p*.jsonl.gz")):
        m = re.search(r"\.p(\d+)\.jsonl\.gz$", g)
        if m:
            more.append((int(m.group(1)), g))
    p = os.path.join(TICKS, f"{day}.jsonl.gz")
    return ([p] if os.path.exists(p) else []) + [g for _, g in sorted(more)]


def fnum(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def do_day(day, trs):
    t0 = time.time(); nl = 0; notes = []
    for t in trs:
        trig = t["trigger_t"] or t["t_in"]
        t["w0"] = trig - 30; t["w1"] = max(t["t_out"], trig + 200 + 1800) + 900
    want = {t["key"] for t in trs}
    qs = {k: [] for k in want}; ds = {k: [] for k in want}
    lo = min(t["w0"] for t in trs) * 1e9; hi = max(t["w1"] for t in trs) * 1e9
    done = False
    for pn, p in enumerate(parts(day), 1):
        tok = {}; rx = None
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    nl += 1
                    if line.startswith(b'{"k":"reg"'):
                        tok = {}
                        for it in json.loads(line)["d"]:
                            if it.get("key") in want:
                                if it.get("token"): tok[it["token"]] = (it["key"], 0)
                                if it.get("depth_token"): tok[it["depth_token"]] = (it["key"], 1)
                                elif it.get("token"):          # depth added later by the dashboard: same id, .2!
                                    tok[it["token"].replace(".1!", ".2!")] = (it["key"], 1)
                        rx = re.compile(b'\{"k":"p","t":\d+,"d":\["(?:' + b"|".join(re.escape(x.encode()) for x in tok) + b')"') if tok else None
                        continue
                    if rx is None or not rx.match(line):
                        continue
                    try:
                        r = json.loads(line)
                    except Exception:
                        continue
                    if r.get("k") != "p" or not lo <= r["t"] <= hi:
                        if r.get("k") == "p" and r["t"] > hi:
                            done = True; break
                        continue
                    d = r["d"]; key, dep = tok[d[0]]; s = r["t"] / 1e9
                    if dep:
                        try:
                            lv = [[fnum(x[0]), fnum(x[1]), fnum(x[4]), fnum(x[5])] for x in d[2][:5]]
                        except Exception:
                            continue
                        lv += [[np.nan] * 4] * (5 - len(lv))
                        ds[key].append([s] + [v for l in lv for v in l])
                    elif len(d) == 23:
                        qs[key].append([s, fnum(d[2]), fnum(d[6]), fnum(d[7]), fnum(d[8]), fnum(d[9]), fnum(d[10]), fnum(d[12])])
        except (EOFError, OSError, zlib.error) as e:
            notes.append(f"part {pn} ends early: {type(e).__name__}")
        if done:
            break
    for n, t in enumerate(trs, 1):
        a = np.array(qs[t["key"]], float).reshape(-1, 8); b = np.array(ds[t["key"]], float).reshape(-1, 21)
        a = a[(a[:, 0] >= t["w0"]) & (a[:, 0] <= t["w1"])]; b = b[(b[:, 0] >= t["w0"]) & (b[:, 0] <= t["w1"])]
        np.savez_compressed(os.path.join(OUT, f"{day}_{n:02d}.npz"), q=a, d=b, meta=json.dumps(t))
        notes.append(f"{n}:q{len(a)}/d{len(b)}")
    print(day, f"trades {len(trs)} lines {nl} {time.time()-t0:.0f}s |", "; ".join(notes), flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T, miss = load()
    print("trades", sum(map(len, T.values())), "days", len(T), "unmatched", miss, flush=True)
    for day in (sys.argv[1:] or sorted(T)):
        do_day(day, T[day])
    print("DONE", flush=True)
