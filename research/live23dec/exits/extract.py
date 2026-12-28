"""Task X step 1: per-trade 1-second price paths from the recorded tick tapes.
Read-only on data/; writes only research/live23dec/exits/paths/.  No apex imports.
Run: py -3.13 -I research/live23dec/exits/extract.py [day ...]
"""
import ctypes, glob, gzip, json, os, re, sys, time, zlib
import numpy as np
try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PAPER = os.path.join(ROOT, "data", "paper")
TICKS = os.path.join(ROOT, "data", "ticks")
OUT = os.path.join(HERE, "paths")
SPOT = "NIFTY|SPOT"


def trades_of(day):
    out, pend = [], {}
    with open(os.path.join(PAPER, f"conductor_{day}.jsonl"), encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            e = d.get("event")
            if e == "entry":
                pend[d.get("key")] = d
            elif e == "exit":
                en = pend.pop(d.get("key"), None)
                if en is None:
                    continue
                out.append(dict(day=day, n=len(out) + 1, book=d.get("book"), key=d["key"], t_in=en["t"], t_out=d["t"],
                                time_in=en["time"], time_out=d["time"], entry=en["entry"], exit=d["exit"], lots=en.get("lots"),
                                reason=d.get("reason"), ret=d.get("ret_pct"), pnl=d.get("pnl_rs"), why=en.get("why"),
                                fill_entry=d.get("fill_entry"), fill_exit=d.get("fill_exit"), fees=d.get("fees_rs"),
                                net=d.get("net_rs"), capital=d.get("capital"), fill_delay=en.get("fill_delay_s")))
    return out


def parts(day):
    ps = [os.path.join(TICKS, f"{day}.jsonl.gz")]
    more = []
    for g in glob.glob(os.path.join(TICKS, f"{day}.p*.jsonl.gz")):
        m = re.search(r"\.p(\d+)\.jsonl\.gz$", g)
        if m:
            more.append((int(m.group(1)), g))
    return [p for p in ps if os.path.exists(p)] + [g for _, g in sorted(more)]


def fnum(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def do_day(day):
    trs = trades_of(day)
    if not trs:
        print(day, "no trades", flush=True); return
    want = {t["key"] for t in trs} | {SPOT}
    q = {k: {} for k in want}          # key -> {second: (ltp,bid,bqty,ask,aqty)}  last packet of the second wins
    t0 = time.time(); nl = 0; nq = 0; notes = []
    for pn, p in enumerate(parts(day), 1):
        tok2key = {}; rx = None
        try:
            with gzip.open(p, "rb") as f:
                for line in f:
                    nl += 1
                    if line.startswith(b'{"k":"reg"'):
                        r = json.loads(line)
                        tok2key = {}
                        for it in r["d"]:
                            if it.get("key") in want and it.get("token"):
                                tok2key[it["token"]] = (it["key"], it.get("seg", "fo"))
                        miss = want - {k for k, _ in tok2key.values()}
                        if miss:
                            notes.append(f"part {pn}: registry lacks {sorted(miss)}")
                        rx = re.compile(b'"d":\\["(?:' + b"|".join(re.escape(t.encode()) for t in tok2key) + b')"') if tok2key else None
                        continue
                    if rx is None or not rx.search(line):
                        continue
                    try:
                        r = json.loads(line)
                    except Exception:
                        continue
                    d = r.get("d")
                    if r.get("k") != "p" or not isinstance(d, list):
                        continue
                    key, seg = tok2key.get(d[0], (None, None))
                    if key is None:
                        continue
                    n = len(d)
                    if (seg == "fo" and n != 23) or (seg == "eq" and n != 21):
                        continue
                    s = int(r["t"]) // 1000000000
                    ltp = fnum(d[2])
                    prev = q[key].get(s)
                    if not (ltp > 0) and prev is not None:
                        ltp = prev[0]
                    q[key][s] = (ltp, fnum(d[6]), fnum(d[7]), fnum(d[8]), fnum(d[9]))
                    nq += 1
        except (EOFError, OSError, zlib.error, gzip.BadGzipFile) as e:
            notes.append(f"part {pn} ends early: {type(e).__name__}")
    # session end 15:25 IST from the day's own clock: seconds since IST midnight
    sp = q[SPOT]
    for t in trs:
        s0 = int(t["t_in"]) - 5
        ist_mid = ((int(t["t_in"]) + 19800) // 86400) * 86400 - 19800
        s1 = ist_mid + 15 * 3600 + 25 * 60
        n = max(s1 - s0 + 1, 1)
        a = np.full((n, 7), np.nan, np.float32)      # ltp bid bqty ask aqty age spot
        d = q[t["key"]]
        prior = [s for s in d if s < s0]
        cur = d[max(prior)] if prior else None; last_s = max(prior) if prior else None
        ps = [s for s in sp if s < s0]
        scur = sp[max(ps)][0] if ps else np.nan
        for i in range(n):
            s = s0 + i
            v = d.get(s)
            if v is not None:
                if cur is not None and not (v[0] > 0):
                    v = (cur[0],) + v[1:]
                cur = v; last_s = s
            if cur is not None:
                a[i, :5] = cur; a[i, 5] = s - last_s
            v = sp.get(s)
            if v is not None and v[0] > 0:
                scur = v[0]
            a[i, 6] = scur
        t["s0"] = s0; t["n_quotes"] = sum(1 for s in d if s0 <= s <= s1)
        np.savez_compressed(os.path.join(OUT, f"{day}_{t['n']:02d}.npz"), a=a, meta=json.dumps(t))
    print(day, f"trades {len(trs)} lines {nl} quotes {nq} parts {len(parts(day))} {time.time()-t0:.0f}s",
          "| " + "; ".join(notes) if notes else "", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    days = sys.argv[1:] or sorted(os.path.basename(p)[10:20] for p in glob.glob(os.path.join(PAPER, "conductor_2026-*.jsonl")))
    for day in days:
        if day == "2026-11-06":
            continue
        if not parts(day):
            print(day, "NO TAPE", flush=True); continue
        do_day(day)
    print("DONE", flush=True)
