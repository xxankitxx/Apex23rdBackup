"""The nightly level file of the mem_brk shadow book (16 Dec 2026): data/learning/fall_levels.json.

For every recorded session with a session before it, and for the session that follows the last one ("next"): per
contract of that session's weekly, the previous session's largest fall of 30 % or more (minute highs and lows of the
last traded price), its top, and the contracts traded per minute while it fell. A contract that traded back to its
top later in that session has no level. Identical arithmetic to research/setups16dec/tape.py, which tested it.

Reads research/itm5dec/out/opt_<day>.npz (the nightly opt_extract step writes it) and, for a session after an expiry
day, optnext_<day>.npz: next week's contracts on that expiry day, which this script extracts from the tape when the
file is missing. No broker calls.

    py -3.13 research/conductor/fall_levels.py [day, ignored] [out]"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "itm5dec"))
from apex import fsutil                                                    # noqa: E402
from apex.engine.council import mem_brk as MB                              # noqa: E402

SRC = os.path.join(ROOT, "research", "itm5dec", "out")
NS, NM, FALL = 22500, 375, 0.30


def _ff(x):
    """forward fill along the seconds (NaN until the first packet)."""
    a = x.reshape(len(x), -1).copy()
    ok = np.isfinite(a)
    idx = np.where(ok, np.arange(len(a))[:, None], 0)
    np.maximum.accumulate(idx, axis=0, out=idx)
    a = a[idx, np.arange(a.shape[1])[None, :]]
    a[~np.maximum.accumulate(ok, axis=0)] = np.nan
    return a.reshape(x.shape)


def load(path):
    z = np.load(path, allow_pickle=True)
    K = z["K"].astype(float)
    ltp = _ff(z["ltp"][:NS].astype(float))
    q = np.nan_to_num(_ff(z["ttq"][:NS].astype(float)))
    q = np.cumsum(np.clip(np.diff(q, axis=0, prepend=q[:1]), 0, None), axis=0)     # a counter reset is not a sale
    m = ltp.reshape(NM, 60, len(K), 2)
    mh = np.nanmax(np.where(np.isfinite(m), m, -np.inf), axis=1)
    ml = np.nanmin(np.where(np.isfinite(m), m, np.inf), axis=1)
    mh[~np.isfinite(mh)] = np.nan
    ml[~np.isfinite(ml)] = np.nan
    qe = q[59::60]
    mv = np.diff(np.concatenate([np.zeros((1,) + qe.shape[1:]), qe]), axis=0)
    avg = _ff(z["avg"][:NS].astype(float)) if "avg" in z.files else np.full(ltp.shape, np.nan)
    return {"K": K, "exp": str(z["expiry"]), "ltp": ltp, "mh": mh, "ml": ml, "mv": mv, "avg": avg, "q": q}


def avwap_facts(S):
    """16 Dec (the side-watch panel, apex/engine/sidewatch.py): per contract, what tomorrow needs to carry the AVWAP
    anchored at THIS session's first candle: the session's average traded price (the exchange's own figure) and
    quantity at the close, and where the 15-minute candles of the last traded price stood against that line at the
    close: 1 = the last decided candle was wholly above it, 0 = wholly below, -1 = no candle was wholly on one side."""
    out = {}
    for j, K in enumerate(S["K"]):
        for r, rr in ((0, "CE"), (1, "PE")):
            a, q, l = S["avg"][:, j, r], S["q"][:, j, r], S["ltp"][:, j, r]
            ok = np.isfinite(a) & (a > 0)
            if not ok.any() or not q[-1] > 0:
                continue
            st = -1
            for b in range(0, NS, 900):
                seg, line = l[b:b + 900], a[b + 899]
                if np.isfinite(seg).any() and np.isfinite(line) and line > 0:
                    if np.nanmin(seg) > line:
                        st = 1
                    elif np.nanmax(seg) < line:
                        st = 0
            out[f"{int(K)}|{rr}"] = [round(float(a[np.flatnonzero(ok)[-1]]), 2), float(q[-1]), st]
    return out


def fall_of(h, l, v):
    ok = np.isfinite(h) & np.isfinite(l)
    if ok.sum() < 30:
        return None
    hh = np.where(ok, h, -np.inf)
    runmax = np.maximum.accumulate(hh)
    arg = np.zeros(NM, int)
    m, k0 = -np.inf, 0
    for i in range(NM):
        if hh[i] > m:
            m, k0 = hh[i], i
        arg[i] = k0
    with np.errstate(invalid="ignore", divide="ignore"):
        dd = np.where(ok & (np.arange(NM) > arg), 1 - l / runmax, -np.inf)
    i2 = int(np.argmax(dd))
    if not np.isfinite(dd[i2]) or dd[i2] < FALL:
        return None
    i1 = int(arg[i2])
    vv = v[i1:i2 + 1]
    return {"H": float(h[i1]), "i1": i1, "i2": i2, "fall": float(dd[i2]), "vf": float(np.mean(vv)) if len(vv) else float("nan")}


def levels(S):
    """{"strike|rr": {H, vf, fall}} of one loaded session, for the session after it."""
    out = {}
    for j, K in enumerate(S["K"]):
        for r, rr in ((0, "CE"), (1, "PE")):
            f = fall_of(S["mh"][:, j, r], S["ml"][:, j, r], S["mv"][:, j, r])
            if f is None or not np.isfinite(f["vf"]) or f["vf"] <= 0 or f["H"] < MB.N["MIN_PX"]:
                continue
            after = S["ltp"][(f["i2"] + 1) * 60:, j, r]
            if np.nanmax(np.where(np.isfinite(after), after, -np.inf), initial=-np.inf) >= f["H"]:
                continue                                                   # it already came back to its top
            out[f"{int(K)}|{rr}"] = {"H": round(f["H"], 2), "vf": round(f["vf"], 2), "fall": round(f["fall"], 4)}
    return out


def highs(S):
    """{"strike|rr": the session's highest last traded price}. 30 Dec (mem_day): a fall two or three sessions old still
    counts only if no session since then traded back to its top."""
    out = {}
    for j, K in enumerate(S["K"]):
        for r, rr in ((0, "CE"), (1, "PE")):
            h = S["mh"][:, j, r]
            if np.isfinite(h).any():
                out[f"{int(K)}|{rr}"] = round(float(np.nanmax(h)), 2)
    return out


def prev_source(day, src=SRC, extract=True):
    """The file holding, for session `day`, the contracts the NEXT session trades: the day's own weekly, or next
    week's when `day` is its expiry day. (path, expiry) or (None, why)."""
    p = os.path.join(src, f"opt_{day}.npz")
    if not os.path.exists(p):
        return None, "no option file for " + day
    exp = str(np.load(p, allow_pickle=True)["expiry"])
    if exp != day:
        return p, exp
    q = os.path.join(src, f"optnext_{day}.npz")
    if not os.path.exists(q) and extract:
        import extract as X
        X.one(day, 1, q)
    if not os.path.exists(q):
        return None, "next week's contracts of " + day + " are not on tape"
    return q, str(np.load(q, allow_pickle=True)["expiry"])


def build(out=None, src=SRC, extract=True):
    out = MB.PATH if out is None else out
    days = sorted(f[4:14] for f in os.listdir(src) if f.startswith("opt_") and f.endswith(".npz"))
    rec = {"version": 1, "days": {}, "next": None}
    made = {}
    for d in days:
        p, exp = prev_source(d, src, extract)
        if p is None:
            print(d, exp)
            continue
        S = load(p)
        made[d] = {"asof": d, "expiry": exp, "levels": levels(S), "high": highs(S), "avwap": avwap_facts(S)}
    for a, b in zip(days, days[1:]):
        if a in made:
            rec["days"][b] = made[a]
    if days and days[-1] in made:
        rec["next"] = made[days[-1]]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = f"{out}.tmp{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    fsutil.replace(tmp, out)
    return rec


def main(argv):
    """17 Dec: the nightly passes the DAY as the argument (research/nightly_all.py); the first version took it for
    the output path and would have written the levels into a file named after the day, leaving the live file stale.
    A date is never a path. Exit code 1 when there is no block for the next session, so the nightly shows it."""
    arg = [a for a in argv if not (len(a) == 10 and a[4] == "-" and a[7] == "-")]
    r = build(arg[0] if arg else None)
    nx = r["next"] or {}
    print(f"fall levels: {len(r['days'])} past sessions; next = after {nx.get('asof')}, expiry {nx.get('expiry')}, "
          f"{len(nx.get('levels') or {})} contracts with a level, {len(nx.get('avwap') or {})} with AVWAP figures")
    return 0 if nx.get("asof") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
