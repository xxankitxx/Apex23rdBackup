"""13 Dec: the facts the open-interest money study needs that the 5 Dec extract (research/itm5dec) does not hold.
Reads the tapes only; writes research/oiregime13dec/out/aux_<day>.npz. Nothing under data/ is written.

    py -3.13 research/oiregime13dec/extract.py [day ...]       every taped day not yet done

Per day, on the same 22,501-second grid from 09:15:00 (last packet of each second, NaN where no packet):
  fut   [N, 10]  NIFTY futures: ltp, bid, bidq, ask, askq, avg (exchange VWAP of the day), oi, ttq, tbq, tsq
  fbuy, fsell [N] futures traded quantity in that second signed at the packet level: a rise in ttq is a buy when the
                 last price is at or above the ask quoted by the packet before it, a sell at or below that bid;
                 prints between the two are left unsigned (fmid_vol)
  spot, vix [N]
  K1, obuy, osell, omidv [N, K1, 2]  the same signing for every option of the nearest expiry (CE, PE)
  K2, exp2 and ltp2, bid2, ask2, avg2, oi2, ttq2, tbq2, tsq2 [N, K2, 2]   the options of the next expiry on tape
  KC, ct [T], coi [T, KC, 2]   the broker's whole-chain open interest snapshots of the nearest expiry (about one a
                 minute, all strikes, OI only), ct = seconds from 09:15 (negative before the open)
"""
import glob, gzip, json, os, sys
from datetime import datetime, timezone, timedelta
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "research", "oiregime13dec", "out")
N = 22501
IST = timezone(timedelta(hours=5, minutes=30))
OF = dict(ltp=2, bid=6, ask=8, avg=11, oi=12, ttq=14, tbq=15, tsq=16)
FF = (2, 6, 7, 8, 9, 11, 12, 14, 15, 16)


def fl(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def one(day):
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=IST).timestamp()
    tok1, tok2, exp1, exp2 = {}, {}, None, None
    ftok = stok = vtok = None
    fut = np.full((N, len(FF)), np.nan)
    fbuy, fsell, fmidv = np.zeros(N), np.zeros(N), np.zeros(N)
    spot, vix = np.full(N, np.nan), np.full(N, np.nan)
    fprev = None                                   # (bid, ask, ttq) of the futures packet before
    oprev, osgn = {}, {}                           # option -> (bid, ask, ttq); option -> {sec: [buy, sell, mid]}
    rows2 = {}
    chains = []
    for fn in sorted(glob.glob(os.path.join(ROOT, "data", "ticks", day + "*.jsonl.gz"))):
        try:
            with gzip.open(fn, "rt", encoding="utf-8", errors="replace") as f:
                for l in f:
                    if l.startswith('{"k":"p"'):
                        a = l.find('"d":["')
                        if a < 0:
                            continue
                        b = l.find('"', a + 6)
                        tk = l[a + 6:b]
                        o1 = tok1.get(tk)
                        o2 = tok2.get(tk) if o1 is None else None
                        if o1 is None and o2 is None and tk != ftok and tk != stok and tk != vtok:
                            continue
                        try:
                            r = json.loads(l)
                        except ValueError:
                            continue
                        x = r["d"]
                        i = int(r["t"] / 1e9 - t_open)
                        if not 0 <= i < N:
                            if o1 is not None and len(x) == 23:          # keep the signing state across the open
                                oprev[o1] = (fl(x[6]), fl(x[8]), fl(x[14]))
                            elif tk == ftok and len(x) == 23:
                                fprev = (fl(x[6]), fl(x[8]), fl(x[14]))
                            continue
                        if tk == stok:
                            spot[i] = fl(x[2])
                        elif tk == vtok:
                            vix[i] = fl(x[2])
                        elif tk == ftok:
                            if len(x) != 23:
                                continue
                            fut[i] = [fl(x[c]) for c in FF]
                            bid, ask, ttq, ltp = fl(x[6]), fl(x[8]), fl(x[14]), fl(x[2])
                            if fprev is not None and ttq > fprev[2]:
                                dv = ttq - fprev[2]
                                if ltp >= fprev[1] > 0:
                                    fbuy[i] += dv
                                elif 0 < ltp <= fprev[0]:
                                    fsell[i] += dv
                                else:
                                    fmidv[i] += dv
                            fprev = (bid, ask, ttq)
                        elif o1 is not None:
                            if len(x) != 23:
                                continue
                            bid, ask, ttq, ltp = fl(x[6]), fl(x[8]), fl(x[14]), fl(x[2])
                            p = oprev.get(o1)
                            if p is not None and ttq > p[2]:
                                dv = ttq - p[2]
                                s = osgn.setdefault(o1, {}).setdefault(i, [0.0, 0.0, 0.0])
                                if ltp >= p[1] > 0:
                                    s[0] += dv
                                elif 0 < ltp <= p[0]:
                                    s[1] += dv
                                else:
                                    s[2] += dv
                            oprev[o1] = (bid, ask, ttq)
                        else:
                            if len(x) == 23:
                                rows2.setdefault(o2, {})[i] = x
                    elif l.startswith('{"k":"chai'):
                        try:
                            r = json.loads(l)
                        except ValueError:
                            continue
                        dd = r["d"]
                        if isinstance(dd, dict) and dd.get("oi") and (exp1 is None or dd.get("expiry") == exp1):
                            chains.append((r["t"] / 1e9 - t_open, dd["oi"]))
                    elif l.startswith('{"k":"vix"'):
                        try:
                            r = json.loads(l)
                        except ValueError:
                            continue
                        i = int(r["t"] / 1e9 - t_open)
                        if 0 <= i < N and np.isnan(vix[i]):
                            vix[i] = fl(r["d"])
                    elif l.startswith('{"k":"reg"'):
                        try:
                            reg = json.loads(l)["d"]
                        except ValueError:
                            continue
                        es = sorted({r["expiry"] for r in reg if "|OPT|" in r.get("key", "")} - {""})
                        es = [e for e in es if e >= day]
                        if exp1 is None and es:
                            exp1 = es[0]
                            exp2 = es[1] if len(es) > 1 else None
                        for r in reg:
                            k = r.get("key", "")
                            if k == "NIFTY|FUT":
                                ftok = r["token"]
                            elif k == "NIFTY|SPOT":
                                stok = r["token"]
                            elif k == "INDIAVIX|SPOT":
                                vtok = r["token"]
                            elif "|OPT|" in k and k.startswith("NIFTY|"):
                                o = (int(float(r["strike"])), 0 if k.endswith("CE") else 1)
                                if r.get("expiry") == exp1:
                                    tok1[r["token"]] = o
                                elif exp2 and r.get("expiry") == exp2:
                                    tok2[r["token"]] = o
        except (EOFError, OSError):
            pass
    if not np.isfinite(fut[:, 0]).any():
        return 0
    K1 = np.array(sorted({k for k, _ in osgn} | {k for k, _ in oprev}))
    k1 = {k: j for j, k in enumerate(K1)}
    S = np.zeros((3, N, len(K1), 2), dtype=np.float32)
    for (k, s), sec in osgn.items():
        for i, v in sec.items():
            S[:, i, k1[k], s] = v
    K2 = np.array(sorted({k for k, _ in rows2}))
    k2 = {k: j for j, k in enumerate(K2)}
    A2 = {f: np.full((N, len(K2), 2), np.nan, dtype=np.float64 if f in ("ttq", "oi", "tbq", "tsq") else np.float32) for f in OF}
    for (k, s), sec in rows2.items():
        for i, x in sec.items():
            for f, c in OF.items():
                A2[f][i, k2[k], s] = fl(x[c])
    KC = np.array(sorted({int(float(k)) for _, o in chains for k in o}))
    kc = {k: j for j, k in enumerate(KC)}
    coi = np.full((len(chains), len(KC), 2), np.nan)
    for n, (_, o) in enumerate(chains):
        for k, v in o.items():
            j = kc[int(float(k))]
            coi[n, j, 0] = fl(v.get("call"))
            coi[n, j, 1] = fl(v.get("put"))
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(os.path.join(OUT, f"aux_{day}.npz"), exp1=str(exp1), exp2=str(exp2), t_open=t_open,
                        fut=fut, fbuy=fbuy.astype(np.float32), fsell=fsell.astype(np.float32), fmidv=fmidv.astype(np.float32),
                        spot=spot, vix=vix, K1=K1, obuy=S[0], osell=S[1], omidv=S[2],
                        K2=K2, **{k + "2": v for k, v in A2.items()},
                        KC=KC, ct=np.array([c[0] for c in chains]), coi=coi)
    return int(np.isfinite(fut[:, 0]).sum())


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    have = sorted({os.path.basename(p)[4:14] for p in glob.glob(os.path.join(ROOT, "research", "itm5dec", "out", "opt_*.npz"))})
    days = [d for d in have if not os.path.exists(os.path.join(OUT, f"aux_{d}.npz")) and (len(sys.argv) < 2 or d in sys.argv[1:])]
    print(len(days), "days to read", flush=True)
    with ProcessPoolExecutor(4) as ex:
        for d, n in zip(days, ex.map(one, days)):
            print(d, n, flush=True)
