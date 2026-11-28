"""28-29 Nov (docs/118): the running live score of the reach card.

    py -3.13 -m apex.reach_score              the two live books, every finished day
    py -3.13 -m apex.reach_score 2026-12      only days starting with this text
    py -3.13 -m apex.reach_score "" --today   include today's file as well

Reads the closed trades in data/paper/<day>.json and sets what each trade's own card said at entry against what
then happened. The card fits two years of history on average; the recorded month ran better than that. This count
says, as live trades arrive, which of the two the market is following.

Rules it keeps (each one was a fault in the first version, docs/118):
  * a day file is read in one go and closed before it is parsed, and TODAY's file is skipped unless --today is
    given: parsing takes seconds, and on Windows an open handle blocks the engine's own save of that file;
  * only the two live source books are counted. Their copies (the account, and twin books that hold the same
    trades) would print the same evidence several times;
  * the opening-range book gets one line only: whether the premium showed +20 % while the book held the trade.
    The card's number is for holding to the stop or the flatten, so that line reads low by design; its stop chance
    cannot be compared with the book's exits at all and is not printed;
  * under 50 trades the line says so: the gap between predicted and happened is then mostly luck."""
import datetime
import glob
import json
import math
import os
import sys

from . import config
from .engine import reach as R

BOOKS = ("apex_edge", "spot_orb45")
ENOUGH = 50


def collect(paper_dir, prefix="", today=False, books=BOOKS):
    """({(book, kind): [outcome, ...]}, [files that could not be read])."""
    out, bad = {}, []
    now = datetime.date.today().isoformat()
    for path in sorted(glob.glob(os.path.join(paper_dir, f"{prefix}*.json"))):
        if not today and os.path.basename(path).startswith(now):
            continue
        try:
            with open(path, "rb") as f:
                raw = f.read()                            # the handle is closed before the slow part
            day = json.loads(raw)
        except (OSError, ValueError):
            bad.append(os.path.basename(path))
            continue
        for name in books:
            book = day.get(name) if isinstance(day, dict) else None
            for t in (book.get("trades") or []) if isinstance(book, dict) else ():
                if t.get("src"):                          # a copy of another book's trade
                    continue
                o = R.outcome(t)
                if o:
                    out.setdefault((name, o["kind"]), []).append(o)
    return out, bad


def tally(rows, pred, hap):
    """(n, mean predicted, happened, luck) in 100 for one pair of fields; rows with a None are left out. `luck` is
    one standard error of `happened` if the card were exactly right and the trades independent (they are not quite:
    trades of one day move together, so the true margin is somewhat wider)."""
    x = [(r[pred], r[hap]) for r in rows if r.get(pred) is not None and r.get(hap) is not None]
    if not x:
        return None
    n = len(x)
    p = sum(a for a, _ in x) / n
    h = 100.0 * sum(1 for _, b in x if b) / n
    return n, p, h, math.sqrt(max(p * (100.0 - p), 0.0) / n)


def _line(label, t):
    n, p, h, se = t
    k = round(h * n / 100.0)
    few = f" — only {n} trades: too few to judge, the gap is mostly luck" if n < ENOUGH else ""
    return f"    {label}: card said {p:.0f} in 100, happened {k} of {n} trades ({h:.0f} in 100, luck about +- {se:.0f}){few}"


def report(found, bad=()):
    lines = []
    if not found:
        lines.append("No closed trade of the live books carries a version-3 reach card yet "
                     "(cards are written from the first session after 28 Nov; today's file needs --today).")
    for (name, kind), rows in sorted(found.items()):
        lines.append(f"{name}: {len(rows)} trades with a matched card")
        if kind == "pullback":
            for label, pred, hap in (("+20 % target first", "p20", "hit20"), ("-10 % stop first", "p_stop", "stopped")):
                t = tally(rows, pred, hap)
                if t:
                    lines.append(_line(label, t))
        else:
            t = tally(rows, "p20", "hit20")
            if t:
                lines.append(_line("+20 % shown WHILE HELD (the card is for holding to the end, so this reads low)", t))
    if bad:
        lines.append("Not read (locked or damaged), so the counts above are short: " + ", ".join(bad))
    return "\n".join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    today = "--today" in argv
    argv = [a for a in argv if a != "--today"]
    found, bad = collect(os.path.join(config.DATA_DIR, "paper"), argv[0] if argv else "", today)
    print(report(found, bad))


if __name__ == "__main__":
    main()
