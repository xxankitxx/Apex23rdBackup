"""Per-second option facts from the recorded ticks, every strike on tape, one file a day. Reads the tapes only.
Each option quote on tape carries: last traded price, the exchange's average traded price of the day (its VWAP),
cumulative traded quantity, open interest, total buy quantity and total sell quantity resting in the book, best bid/ask.
    py -3.13 research/itm5dec/extract.py            every day not yet done
Out: research/itm5dec/out/opt_<day>.npz   K, expiry, t_open and [22501, K, 2 (CE, PE)] arrays ltp, avg, ttq, oi, tbq, tsq,
bid, ask: the last packet of each second, NaN until the first packet (no forward fill here)."""
import glob, gzip, json, os, sys
from datetime import datetime, timezone, timedelta
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "research", "itm5dec", "out")
N = 22501
IST = timezone(timedelta(hours=5, minutes=30))
F = dict(ltp=2, bid=6, ask=8, avg=11, oi=12, ttq=14, tbq=15, tsq=16)


def one(day, which=0, out=None):
    """which=0: the nearest expiry (the nightly file). which=1 (16 Dec): NEXT week's contracts, which the feed also
    records every day; written to `out` (research/conductor/fall_levels.py needs them on an expiry day)."""
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=IST).timestamp()
    tok, rows, exp = {}, {}, None
    for fn in sorted(glob.glob(os.path.join(ROOT, "data", "ticks", day + "*.jsonl.gz"))):
        try:
            with gzip.open(fn, "rt", encoding="utf-8", errors="replace") as f:
                for l in f:
                    if l.startswith('{"k":"p"'):
                        a = l.find('"d":["')
                        if a < 0:
                            continue
                        b = l.find('"', a + 6)
                        o = tok.get(l[a + 6:b])
                        if o is None:
                            continue
                        try:
                            r = json.loads(l)
                        except ValueError:
                            continue
                        x = r["d"]
                        if len(x) != 23:
                            continue
                        i = int(r["t"] / 1e9 - t_open)
                        if 0 <= i < N:
                            rows.setdefault(o, {})[i] = x
                    elif l.startswith('{"k":"reg"'):
                        try:
                            reg = json.loads(l)["d"]
                        except ValueError:
                            continue
                        es = sorted({r["expiry"] for r in reg if r.get("kind") == "opt" or "|OPT|" in r.get("key", "")} - {""})
                        es = [e for e in es if e >= day]
                        if exp is None and es:
                            exp = es[which] if len(es) > which else '-'
                        for r in reg:
                            if "|OPT|" in r.get("key", "") and r.get("expiry") == exp:
                                tok[r["token"]] = (int(float(r["strike"])), 0 if r["key"].endswith("CE") else 1)
        except (EOFError, OSError):
            pass
    if not rows:
        return 0
    K = np.array(sorted({k for k, _ in rows}))
    kix = {k: j for j, k in enumerate(K)}
    A = {f: np.full((N, len(K), 2), np.nan, dtype=np.float64 if f in ("ttq", "oi", "tbq", "tsq") else np.float32) for f in F}
    n = 0
    for (k, s), sec in rows.items():
        j = kix[k]
        for i, x in sec.items():
            n += 1
            for f, c in F.items():
                try:
                    v = float(x[c])
                except (TypeError, ValueError):
                    continue
                A[f][i, j, s] = v
    np.savez_compressed(out or os.path.join(OUT, f"opt_{day}.npz"), K=K, expiry=str(exp), t_open=t_open, **A)
    return n


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    days = sorted({os.path.basename(p)[:10] for p in glob.glob(os.path.join(ROOT, "data", "ticks", "*.jsonl.gz"))})
    days = [d for d in days if not os.path.exists(os.path.join(OUT, f"opt_{d}.npz")) and (len(sys.argv) < 2 or d in sys.argv[1:])]
    with ProcessPoolExecutor(max_workers=5) as ex:
        for d, n in zip(days, ex.map(one, days)):
            print(d, n, flush=True)
