"""Per-second Nifty spot (the index print) from the recorded ticks, one file a day. Reads the tapes only.
    py -3.13 research/reprice7dec/extract_spot.py            every day not yet done
Out: research/reprice7dec/out/spot_<day>.npz   spot[22501] = the last index print of each second, NaN where none."""
import glob, gzip, json, os, sys
from datetime import datetime, timezone, timedelta
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "research", "reprice7dec", "out")
N = 22501
IST = timezone(timedelta(hours=5, minutes=30))


def one(day):
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=IST).timestamp()
    tok = None
    spot = np.full(N, np.nan)
    n = 0
    for fn in sorted(glob.glob(os.path.join(ROOT, "data", "ticks", day + "*.jsonl.gz"))):
        try:
            with gzip.open(fn, "rt", encoding="utf-8", errors="replace") as f:
                for l in f:
                    if l.startswith('{"k":"p"'):
                        if tok is None:
                            continue
                        a = l.find('"d":["')
                        if a < 0 or l[a + 6:l.find('"', a + 6)] != tok:
                            continue
                        try:
                            r = json.loads(l)
                            v = float(r["d"][2])
                        except (ValueError, TypeError, IndexError):
                            continue
                        i = int(r["t"] / 1e9 - t_open)
                        if 0 <= i < N and v > 0:
                            spot[i] = v
                            n += 1
                    elif l.startswith('{"k":"reg"'):
                        try:
                            reg = json.loads(l)["d"]
                        except ValueError:
                            continue
                        for r in reg:
                            if r.get("key") == "NIFTY|SPOT":
                                tok = r["token"]
        except (EOFError, OSError):
            pass
    np.savez_compressed(os.path.join(OUT, f"spot_{day}.npz"), spot=spot, t_open=t_open)
    return n


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    days = sorted({os.path.basename(p)[:10] for p in glob.glob(os.path.join(ROOT, "data", "ticks", "*.jsonl.gz"))})
    days = [d for d in days if not os.path.exists(os.path.join(OUT, f"spot_{d}.npz")) and (len(sys.argv) < 2 or d in sys.argv[1:])]
    with ProcessPoolExecutor(4) as ex:
        for d, n in zip(days, ex.map(one, days)):
            print(d, n, flush=True)
