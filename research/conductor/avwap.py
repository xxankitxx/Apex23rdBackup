"""The files behind the five-day AVWAP line on the trade card and the shadow account conductor_av (5 Dec 2026):

  data/learning/avwap_bars.json   one-minute bars (high, low, close, volume) of the Nifty future on every recorded
                                  session, from the tapes (apex.fastlab). The engine reads the last five before today.
  data/learning/avwap.json        two counted records of the leader's trades by where the entry sat against the
                                  supportive five-day AVWAP (apex/engine/avwap.py: near / far / wrong):
      tape   the leader (c20_9y) stepped through every recorded session, fastlab fills. In-sample.
      real   the leader's pattern on two years of real option minute bars, normal sessions
             (research/tapes3dec/avwap_real.py -> out/avwap_realbars.parquet). Kept from the last file when that
             table is not on disk.
The two records DISAGREE on the far band; the card prints both.

    py -3.13 research/conductor/avwap.py          prints the tables, writes both files"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np                                                         # noqa: E402
from apex import fastlab as FL, fsutil                                     # noqa: E402
from apex.engine import avwap as AV                                        # noqa: E402

BOOK = "c20_9y"
REAL = os.path.join(ROOT, "research", "tapes3dec", "out", "avwap_realbars.parquet")


def one(day):
    D = FL.load_day(day)
    if D is None:
        return day, None, None
    f = D["fmid"].astype(float)[:22500].reshape(375, 60)
    cv = FL._ffill0(D["fvol"].astype(float))[:22500].reshape(375, 60)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            h, l = np.nanmax(f, 1), np.nanmin(f, 1)
    c = np.full(375, np.nan)
    for k in range(375):
        ok = np.isfinite(f[k])
        if ok.any():
            c[k] = f[k][ok][-1]
    v = np.diff(np.r_[cv[0, 0], cv[:, -1]])
    v = np.where(np.isfinite(v) & (v > 0), v, 0.0)
    L = FL.live_day(D)
    T = [dict(b=int(t["i_in"]) // 60, side=t["side"], ret=float(t["ret"])) for t in FL.play(D, L, BOOK)]
    return day, (h, l, c, v), T


def bands(rows):
    out = {}
    for k, ret in rows:
        c = out.setdefault(k, {"n": 0, "lost": 0, "sum": 0.0})
        c["n"] += 1; c["lost"] += int(ret <= 0); c["sum"] += float(ret)
    return out


def show(title, s):
    print(title)
    for k in ("near", "far", "wrong"):
        c = (s.get("bands") or {}).get(k)
        if c and c["n"]:
            print(f"  {AV.BAND_NAMES[k]:32s} {c['n']:5d} trades  {100 * c['lost'] / c['n']:3.0f} % lost  {c['sum'] / c['n']:+6.2f} % a trade  sum {c['sum']:+8.1f}")


def main():
    from concurrent.futures import ProcessPoolExecutor
    days = FL.days()
    with ProcessPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 4) - 2))) as ex:
        R = [r for r in ex.map(one, days) if r[1] is not None]
    S = {d: (d,) + bars for d, bars, _ in R}
    order = sorted(S)
    rows = []
    for d, _bars, T in R:
        prior = [S[x] for x in order if x < d]
        for t in T:
            k = AV.band(AV.gap(AV.levels(prior, S[d], t["b"]), t["side"]))
            if k:
                rows.append((k, t["ret"]))
    tape = {"label": "the recorded days", "book": BOOK, "n_days": len(order), "from": order[0], "to": order[-1], "bands": bands(rows),
            "note": "in-sample, fastlab fills; the first five sessions read fewer earlier days"}
    try:
        with open(AV.REC_PATH, "r", encoding="utf-8") as f:
            real = (json.load(f) or {}).get("real")
    except (OSError, ValueError):
        real = None
    if os.path.exists(REAL):
        import pandas as pd
        X = pd.read_parquet(REAL)
        X = X[X.gap_s.notna()]
        real = {"label": "two years of real option prices", "n_days": int(X.day.nunique()), "from": str(X.day.min()), "to": str(X.day.max()),
                "bands": bands((AV.band(float(g)), float(r)) for g, r in zip(X.gap_s, X.ret)),
                "note": "the leader's pattern on real option minute bars, normal sessions only; not the live fills"}
    f3 = lambda a: [None if not np.isfinite(x) else round(float(x), 2) for x in a]
    for path, obj in ((AV.BARS_PATH, {"days": {d: {"h": f3(S[d][1]), "l": f3(S[d][2]), "c": f3(S[d][3]), "v": [float(x) for x in S[d][4]]} for d in order}}),
                      (AV.REC_PATH, {"band": AV.BAND, "look": AV.LOOK, "tape": tape, "real": real})):
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, separators=(",", ":"))
        fsutil.replace(tmp, path)
    show(f"the recorded days ({len(order)} sessions, {BOOK}, in-sample)", tape)
    if real:
        show(f"two years of real option prices ({real['n_days']} normal sessions, {real['from']} to {real['to']})", real)
    else:
        print("no real-price record on disk (run research/tapes3dec/avwap_real.py)")


if __name__ == "__main__":
    main()
