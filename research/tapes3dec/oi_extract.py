"""Open interest by strike from the recorded ticks ("chain" lines), one small file a day. Reads the tapes only.
    py -3.13 research/tapes3dec/oi_extract.py            every day not yet done
Out: research/tapes3dec/out/oi_<day>.npz  t (epoch s), K (strikes), oi (n, K, 2: call, put), expiry."""
import glob, gzip, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "research", "tapes3dec", "out")


def one(day):
    rows = []
    for fn in sorted(glob.glob(os.path.join(ROOT, "data", "ticks", day + "*.jsonl.gz"))):
        try:
            with gzip.open(fn, "rt", encoding="utf-8", errors="replace") as f:
                for l in f:
                    if l.startswith('{"k":"chain"'):
                        r = json.loads(l)
                        rows.append((r["t"] / 1e9, r["d"].get("expiry"), r["d"].get("oi") or {}))
        except EOFError:
            pass
    if not rows:
        return 0
    exp = rows[0][1]
    rows = [r for r in rows if r[1] == exp]
    K = np.array(sorted({int(float(k)) for r in rows for k in r[2]}))
    kix = {k: i for i, k in enumerate(K)}
    oi = np.full((len(rows), len(K), 2), np.nan)
    for n, r in enumerate(rows):
        for k, v in r[2].items():
            oi[n, kix[int(float(k))]] = (v.get("call", np.nan), v.get("put", np.nan))
    np.savez_compressed(os.path.join(OUT, f"oi_{day}.npz"), t=np.array([r[0] for r in rows]), K=K, oi=oi, expiry=str(exp))
    return len(rows)


if __name__ == "__main__":
    days = sorted({os.path.basename(p)[:10] for p in glob.glob(os.path.join(ROOT, "data", "ticks", "*.jsonl.gz"))})
    for d in days:
        if os.path.exists(os.path.join(OUT, f"oi_{d}.npz")):
            continue
        print(d, one(d), flush=True)
