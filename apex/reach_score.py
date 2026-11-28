"""28 Nov (docs/118): the running live score of the reach card.

    py -3.13 -m apex.reach_score            every book that carries a checked card, all recorded days
    py -3.13 -m apex.reach_score 2026-12    only days starting with this text

Reads the closed trades in data/paper/<day>.json (read-only) and sets what each trade's own card said at entry
against what then happened. The card was checked on a year of history; the recorded month ran better than the year.
This count says, as live trades arrive, which of the two the market is following. With fewer than about 50 trades the
difference between "predicted" and "happened" is mostly luck: the +- column is one standard error of the count."""
import glob
import json
import math
import os
import sys

from . import config
from .engine import reach as R


def collect(paper_dir, prefix=""):
    """{(book, kind): [outcome, ...]} from every day file under paper_dir whose name starts with prefix."""
    out = {}
    for path in sorted(glob.glob(os.path.join(paper_dir, f"{prefix}*.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                day = json.load(f)
        except (OSError, ValueError):
            continue
        for name, book in (day.items() if isinstance(day, dict) else ()):
            if not isinstance(book, dict):
                continue
            for t in book.get("trades") or []:
                if t.get("src"):                          # the account's copy of a book's trade: counted under the book
                    continue
                o = R.outcome(t)
                if o:
                    out.setdefault((name, o["kind"]), []).append(o)
    return out


def tally(rows, pred, hap):
    """(n, mean predicted, happened, standard error) in 100 for one pair of fields; None fields are left out."""
    x = [(r[pred], r[hap]) for r in rows if r.get(pred) is not None and r.get(hap) is not None]
    if not x:
        return None
    n = len(x)
    p = sum(a for a, _ in x) / n
    h = 100.0 * sum(1 for _, b in x if b) / n
    return n, p, h, math.sqrt(max(p * (100.0 - p), 0.0) / n)


def report(found):
    if not found:
        return "No closed trade carries a version-2 reach card yet (cards are written from the first session after 28 Nov)."
    lines = []
    for (name, kind), rows in sorted(found.items()):
        lines.append(f"{name} ({kind}): {len(rows)} trades")
        for label, pred, hap in (("+20 % " + ("shown while held (the card's number is for holding to the stop, so this "
                                              "reads low)" if kind == "orb" else "target"), "p20", "hit20"),
                                 ("stop", "p_stop", "stopped")):
            t = tally(rows, pred, hap)
            if t:
                lines.append(f"    {label}: predicted {t[1]:.0f} in 100, happened {t[2]:.0f} in 100 (+- {t[3]:.0f}, {t[0]} trades)")
    return "\n".join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    print(report(collect(os.path.join(config.DATA_DIR, "paper"), argv[0] if argv else "")))


if __name__ == "__main__":
    main()
