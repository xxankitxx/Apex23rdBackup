"""Nightly count of the two leads of 1 Jan 2027. Reads saved trades and recorded prices only; changes nothing. Run after the close.
    py -3.13 research/box1jan/count_leads.py [last day] or [first day] [last day]      default: from 2027-01-04
Out: data/learning/leads_1jan.md, written again every night.
E  EXPIRY ROOM : Pullback's expiry-day trades, the sale really made (-10 % / +20 %) against a wider -20 % / +40 %, 30 minutes at most.
               The recording keeps one price a second, so the wider exit can miss a target touched inside a second.
V  CALM VIX   : Opening range trades with India VIX above 14.82 at the buy.
Marks, fixed 1 Jan 2027, judged once, at exactly 30 trades:
E passes if the wider exit has fewer losing trades, a better average, and still a better average without the trade it helped most.
V passes if the high-VIX trades lose 60 % or more, average below zero, and still do without the worst one.
Results are estimates using the recorded ask at the buying second and bid at
the selling second, less a fixed 0.30 percentage points. No depth simulation.
Missing evidence in the first 30 cannot be replaced by a later trade.
"""
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "research/loss30"), str(R)]
N = 30
START = "2027-01-04"
VIX_CUT = 14.82
STALE_SECONDS = 5  # 1 Jan source book EXIT_QUOTE_STALE_S, in whole seconds


def positive(x):
    return isinstance(x, (int, float, np.number)) and not isinstance(x, bool) and np.isfinite(x) and x > 0


def result(bid, ask):
    if not (positive(bid) and positive(ask)):
        return np.nan
    return (float(bid) / float(ask) - 1) * 100 - .30


def sell(bid, ask, rule, sl, tg, entry, mins=30, *, flatten=None):
    """One row per second, indexed from the buy. Use only the next second's
    bid after a signal, or the timed exit's own second, whichever comes first.
    Never clamp a truncated series or search later for a favourable quote.
    """
    limit = mins * 60 if flatten is None else min(mins * 60, flatten)
    if limit <= 0 or not len(ask) or not positive(entry):
        return np.nan
    sample = np.asarray(rule[1:limit], dtype=float)
    seen = np.flatnonzero(np.isfinite(sample) & (sample > 0))
    # Cached prices are float32. Compare in paise to preserve exact touches.
    ticks = np.rint(sample[seen] * 100) * 100
    start = round(entry * 100)
    hits = np.flatnonzero((ticks <= start * (100 - sl)) | (ticks >= start * (100 + tg)))
    j = int(seen[hits[0]]) + 2 if len(hits) else limit
    if j >= len(bid) or j > len(rule):
        return np.nan
    # A missing last trade in a sparse second cannot trigger a stop. Longer
    # holes leave the path unknowable even if a good bid returns later.
    if np.diff(np.r_[0, seen[seen + 1 < j] + 1, j]).max() > STALE_SECONDS + 1:
        return np.nan
    return result(bid[j], ask[0])


def expiry(old, new):
    n = len(old); L = [f"expiry room: {n} of {N} counted; lost {sum(x <= 0 for x in old)} at today's 10/20, {sum(x <= 0 for x in new)} at the wider 20/40"]
    if n:
        d = np.array(new) - old; L.append(f"   average {np.mean(old):+.2f} % today, {np.mean(new):+.2f} wider; change without its best trade {np.mean(np.sort(d)[:-1]) if n > 1 else np.nan:+.2f}; worst trade {min(old):+.0f} % and {min(new):+.0f} %")
        L.append("   " + ("NOT SETTLED YET: do not decide on this" if n < N else "PASS" if sum(x <= 0 for x in new) < sum(x <= 0 for x in old) and d.mean() > 0 and np.sort(d)[:-1].mean() > 0 else "FAIL: drop it"))
    return L


def vix(hi, lo):
    n = len(hi); L = [f"calm VIX: {n} of {N} counted above 14.82, {sum(x <= 0 for x in hi)} lost; {len(lo)} at or below, {sum(x <= 0 for x in lo)} lost"]
    if n:
        w = np.mean(sorted(hi)[1:]) if n > 1 else np.nan; L.append(f"   average {np.mean(hi):+.2f} % above" + (f", {np.mean(lo):+.2f} at or below" if lo else "") + f"; above without its worst {w:+.2f}")
        L.append("   " + ("NOT SETTLED YET: do not decide on this" if n < N else "PASS" if sum(x <= 0 for x in hi) >= .6 * n and np.mean(hi) < 0 and w < 0 else "FAIL: drop it"))
    return L


def measure(day, kind, t, cache):
    """Keep the cohort slot even if the second or the contract is missing."""
    row = dict(day=day, group=kind, key=t.get("key"), t=t.get("t_in"))
    if kind == "V":
        v = (t.get("weather_trig") or {}).get("vix")
        if v is None:
            v = (t.get("weather_in") or {}).get("vix")
        if not positive(v):
            return dict(row, missing="unclassified VIX")
        row["vix"] = v
    if not cache or row["key"] not in cache[1]:
        return dict(row, missing="no observed quotes")
    a, keys, base = cache
    if a.ndim != 3 or len(a) != len(keys) or a.shape[2] != 5 or not a.shape[1] or len(keys) != len(set(keys)):
        return dict(row, missing="invalid quote cache shape")
    q = a[keys.index(row["key"])]
    if not positive(row["t"]) or not positive(t.get("t_out")) or t["t_out"] < row["t"]:
        return dict(row, missing="invalid trade clock")
    i, j = int(row["t"]) - base, int(t["t_out"]) - base
    flatten = int(datetime.fromisoformat(day + "T15:00:00+05:30").timestamp()) - base
    if (flatten != 6 * 3600 or not 900 <= i < flatten
            or not i <= j < min(len(q), 24600)):
        return dict(row, missing="trade outside recorded clock")
    # Reject crossed or empty displayed sides before pricing either outcome.
    sides = q[:, 1:5]
    bid, bq, ask, aq = sides.T
    usable = np.isfinite(sides).all(axis=1) & (sides > 0).all(axis=1) & (bid <= ask)
    bids = np.where(usable, bid, np.nan)
    asks = np.where(usable, ask, np.nan)
    original = result(bids[j], asks[i])
    if not np.isfinite(original):
        return dict(row, missing="no usable exact-second ask or bid")
    row["original"] = original
    if kind == "E":
        wider = sell(bids[i:], asks[i:], q[i:, 0], 20, 40, t.get("entry"), flatten=flatten - i)
        if not np.isfinite(wider):
            return dict(row, missing="incomplete rule path or missing scheduled bid")
        row["wider"] = wider
    return row


def rows(a, z, prices, data, frozen):
    for p in sorted((data / "paper").glob("20??-??-??.json")):
        if not a <= p.stem <= z:
            continue
        b = json.loads(p.read_bytes())
        books = b.get("books", b)
        pending = {}
        for book, kind in (("apex_edge", "E"), ("spot_orb45", "V")):
            if kind in frozen:
                continue
            for t in (books.get(book) or {}).get("trades", []):
                if t.get("adjustment") or not t.get("t_out"):
                    continue
                if kind == "E":
                    is_expiry = t["expiry"] == p.stem if t.get("expiry") else t.get("dte_in") == 0
                    if not is_expiry:
                        continue
                key = (kind, t.get("t_in"), t.get("key"))
                if key in pending and pending[key] != t:
                    raise ValueError(f"Conflicting source trades on {p.stem} for {key}")
                pending[key] = t
        if not pending:
            continue
        contracts = {key for _, _, key in pending if key}
        cache = prices(p.stem, contracts, observed_only=True) if contracts else None
        for (kind, _, _), t in sorted(pending.items(), key=lambda pair: pair[0][1] or 0):
            yield measure(p.stem, kind, t, cache)


def summarize(events, frozen):
    """Fix the first 30 by qualification, before filtering by quote availability.
    An unclassified VIX before the 30th high observation blocks that verdict.
    """
    groups = {"E": [], "V": []}
    count = Counter()
    for r in events:
        k = r["group"]
        if k in frozen or count[k] >= N:
            continue
        groups[k].append(r)
        if k == "E" or r.get("vix", 0) > VIX_CUT:
            count[k] += 1
        if all(name in frozen or count[name] >= N for name in groups):
            break

    lines = ["Source-book trades, exact-second top of book less 0.30 percentage points.",
             "One-second estimates only. Full-quantity fills and account availability are unverified."]
    for k in ("E", "V"):
        sample = frozen.get(k, groups[k])
        good = [r for r in sample if "missing" not in r]
        unknown = Counter(r["missing"] for r in sample if "missing" in r)
        if k == "E":
            parts = expiry([r["original"] for r in good], [r["wider"] for r in good])
            n = len(good)
        else:
            hi = [r["original"] for r in good if r["vix"] > VIX_CUT]
            lo = [r["original"] for r in good if r["vix"] <= VIX_CUT]
            n = len(hi)
            parts = vix(hi, lo)
        # Cohort membership is fixed by qualifying signals, not by successful
        # pricing. Missing comparator prices below VIX_CUT do not consume any
        # of the 30 high-VIX slots.
        if count[k] == N or k in frozen:
            frozen.setdefault(k, sample)
            if unknown.get("unclassified VIX") or n < N:
                verdict = ("INCONCLUSIVE: first 30 cannot be identified" if unknown.get("unclassified VIX")
                           else f"INCONCLUSIVE: cohort full, {N - n} missing")
                if n:
                    parts.pop()  # Replace a provisional or priced-only verdict.
                parts.append("   " + verdict)
        if unknown:
            parts.append("   Missing evidence " + ", ".join(f"{reason} ({number})" for reason, number in unknown.items()))
        lines += parts
    return "\n".join(lines)


def main(*days):
    from count_checks import prices, DATA
    from apex import fsutil

    a, z = days if len(days) == 2 else (START, days[0] if days else "9999")
    folder = DATA / "learning"
    lock = folder / "leads_1jan_settled.json"
    write = len(days) < 2
    frozen = json.loads(lock.read_bytes()) if write and lock.exists() else {}
    before = set(frozen)
    events = () if len(before) == 2 else rows(a, z, prices, DATA, frozen)
    out = summarize(events, frozen)
    print(out)
    if write:
        folder.mkdir(parents=True, exist_ok=True)
        if set(frozen) != before:
            fsutil.write_text(str(lock), json.dumps(frozen, allow_nan=False), fsync=True)
        fsutil.write_text(str(folder / "leads_1jan.md"), out + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
