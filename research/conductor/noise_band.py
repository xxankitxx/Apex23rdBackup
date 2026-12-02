"""The nightly band file of the noise_brk shadow book (2 Dec 2026): data/learning/noise_band.json.

For every recorded session with 14 sessions before it, and for the session that follows the last one ("next"):
the average distance of the forward from the day's open at each minute's close over those 14 sessions, and the
close of the session before. Minute closes come from the recorded sessions (apex.fastlab) and, for sessions before
the recording began, from the broker's 1-minute futures bars in the research cache when it is there (read-only).

    py -3.13 research/conductor/noise_band.py [out]"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import fastlab as FL, fsutil                                     # noqa: E402
from apex.engine.council import noise_brk as NB                            # noqa: E402

FUT = os.path.join(ROOT, "data", "research", "14nov", "work", "h1", "fut.parquet")


def minute_closes():
    """{day: (open, 375 minute closes)}: the recorded sessions first, older sessions from the 1-minute bars."""
    out = {}
    if os.path.exists(FUT):
        try:
            import pandas as pd
            F = pd.read_parquet(FUT)
            F = F[F.expiry == F.groupby("day").expiry.transform("min")].sort_values(["day", "ts"])
            for d, g in F.groupby("day"):
                c = g.c.to_numpy(float)
                if len(c) >= 300:
                    out[d] = (float(g.o.iloc[0]), np.pad(c, (0, max(0, 375 - len(c))), mode="edge")[:375])
        except Exception as e:                                             # the cache is a convenience, never a need
            print("older sessions not read:", repr(e))
    for d in FL.days():
        try:
            D = FL.load_day(d)
        except Exception:
            continue
        f = FL._ffill0(D["fwd"])
        if not (f > 0).any():
            continue
        n = min(375, (len(f) - 1) // 60)
        c = np.pad(np.array([f[60 * (m + 1)] for m in range(n)]), (0, 375 - n), mode="edge")
        out[d] = (float(f[np.flatnonzero(f > 0)[0]]), c)
    return out


def band(prev):
    prof = np.mean([np.abs(c / o - 1.0) for o, c in prev], axis=0)
    return dict(prof=[round(float(x), 7) for x in prof], pc=round(float(prev[-1][1][-1]), 2), n_days=len(prev))


def build(out=None, mc=None):
    out = NB.PATH if out is None else out
    mc = minute_closes() if mc is None else mc
    order = sorted(mc); n = NB.N["MIN_DAYS"]
    rec = {"version": 1, "days": {}, "next": None}
    recorded = set(FL.days()) if mc is not None else set()
    for i, d in enumerate(order):
        if i >= n and (d in recorded or not recorded):
            rec["days"][d] = dict(band([mc[x] for x in order[i - n: i]]), frm=order[i - n], to=order[i - 1])
    if len(order) >= n:
        rec["next"] = dict(band([mc[x] for x in order[-n:]]), asof=order[-1], frm=order[-n])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    fsutil.replace(tmp, out)
    return rec


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if not (len(a) == 10 and a[4] == "-" and a[7] == "-")]   # the nightly passes the day: not a path
    r = build(arg[0] if arg else None)
    print(f"noise band: {len(r['days'])} sessions, next made after {(r['next'] or {}).get('asof')}")
