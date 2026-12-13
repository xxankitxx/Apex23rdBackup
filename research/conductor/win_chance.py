"""Nightly: the held trade's win chance and the checked entry chips (apex/engine/winchance.py, docs/130).

Adds every live day that has a tape and is not yet in the stored rows (the option's bid every 30 s from each entry of the
account's books, and what the trade then did), then refits the table and its walk-forward proof.

    py -3.13 research/conductor/win_chance.py [day]        (the day argument is accepted and not needed)"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np                                                          # noqa: E402
from apex import config, fsutil                                             # noqa: E402
from apex.engine import winchance as WC                                     # noqa: E402

BOOKS = ("ts_c20_9y", "c20_9y", "apex_edge", "spot_orb45", "noise_brk")


def first_passage(g, up, dn, secs):
    g = g[: secs + 1]
    a = np.flatnonzero(g >= up)
    b = np.flatnonzero(g <= -dn)
    ia = a[0] if len(a) else 10 ** 9
    ib = b[0] if len(b) else 10 ** 9
    return 0 if ia == ib == 10 ** 9 else (1 if ia < ib else -1)


def trade_row(t, book, day, kind, D, N):
    """one stored row from a finished trade and the day's per-second option table; None when the path cannot be built"""
    K = D["K"].astype(float)
    try:
        k = float(t["key"].split("|")[3])
    except (KeyError, IndexError, ValueError):
        return None
    j = int(np.argmin(np.abs(K - k)))
    r0 = int(round(t["t_in"] - D["t_open"]))
    r1 = int(round(t["t_out"] - D["t_open"]))
    if abs(K[j] - k) > 0.5 or r0 < 0 or r1 >= N or r1 <= r0 or not t.get("entry"):
        return None
    bid = D["opt"][r0:, j, 0 if t["rr"] == "CE" else 1, 0].astype(float)
    ok = np.isfinite(bid) & (bid > 0)
    if ok.sum() < 5:
        return None
    idx = np.where(ok, np.arange(len(bid)), 0)
    np.maximum.accumulate(idx, out=idx)
    bid = bid[idx]
    if not ok[0]:
        bid[: int(np.argmax(ok))] = bid[int(np.argmax(ok))]
    g = 100.0 * (bid / float(t["entry"]) - 1.0)
    n = r1 - r0
    cv = t.get("conviction") or {}
    rc = cv.get("reach") or {}
    carded = cv.get("p_10") is not None and cv.get("probability_status") != "uncalibrated"
    stop = rc.get("stop_pct") or 10
    secs = int((rc.get("minutes") or 30) * 60)
    row = dict(day=day, kind=kind, fam=WC.family(book), t_in=float(t["t_in"]), rr=t["rr"], won=bool(float(t["ret_pct"]) > 0),
               ret=round(float(t["ret_pct"]), 2), g30=[round(float(g[s]), 1) for s in range(WC.STEP_S, min(n, WC.MAX_S), WC.STEP_S)],
               p10=cv.get("p_10") if carded else None, p20=cv.get("p_20") if carded else None, p30=cv.get("p_30") if carded else None,
               p_stop=rc.get("p_stop_first") if carded else None)
    for x in (10, 20, 30):
        row[f"t{x}"] = bool(g[: n + 1].max() >= x)
    row["cstop"] = first_passage(g, 20, stop, secs) == -1
    return row


def day_rows(day, kind, books, D, N):
    out, seen = [], set()
    for b in BOOKS:                                             # the Leader's twin shares its entries: one row per entry
        for t in books.get(b) or ():
            if t.get("exit") is None or t.get("rr") not in ("CE", "PE") or t.get("ret_pct") is None or not t.get("t_in") or not t.get("t_out"):
                continue
            fam = WC.family(b)
            key = (fam, round(t["t_in"]), t["rr"]) if fam == "ts_c20_9y" else (fam, t["t_in"], t["rr"])
            if key in seen:
                continue
            r = trade_row(t, b, day, kind, D, N)
            if r:
                seen.add(key)
                out.append(r)
    return out


def main():
    try:
        with open(WC.ROWS, encoding="utf-8") as f:
            store = json.load(f)
    except (OSError, ValueError):
        store = {"days": [], "rows": []}
    have = set(store["days"])
    from apex import fastlab as FL
    tapes = set(FL.days())
    added = []
    for p in sorted(glob.glob(os.path.join(config.PAPER_DIR, "20??-??-??.json"))):
        day = os.path.basename(p)[:10]
        if day in have or day not in tapes:
            continue
        try:
            with open(p, encoding="utf-8") as f:
                J = json.load(f)
            D = FL.load_day(day)
        except Exception as e:                                  # a day that cannot be read is left for the next night
            print(f"{day}: skipped ({type(e).__name__}: {e})")
            continue
        books = {b: (J.get(b) or {}).get("trades") or [] for b in BOOKS if isinstance(J.get(b), dict)}
        rows = day_rows(day, "live", books, D, FL.N)
        store["rows"] += rows
        store["days"].append(day)
        added.append((day, len(rows)))
    store["days"] = sorted(set(store["days"]))
    if added:
        _write(WC.ROWS, store)
    tbl = WC.fit(store["rows"])
    _write(WC.PATH, tbl)
    pr = tbl.get("proof") or {}
    print(f"{WC.PATH}: {tbl['trades']} trades on {tbl['days']} days (added {added}); unseen-day Brier {pr.get('brier')} against "
          f"{pr.get('brier_flat')} flat; said {pr.get('said')} happened {pr.get('happened')}")


def _write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"))
    fsutil.replace(tmp, path)


if __name__ == "__main__":
    main()
