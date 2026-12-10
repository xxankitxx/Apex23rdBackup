"""10 Dec 2026: does the other books' agreement say anything about a trade? Reads data/paper/<day>.json only."""
import collections
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex.engine import agree as AG                                         # noqa: E402


def main():
    rows = AG.history(os.path.join(ROOT, "data", "paper"))
    print(len(rows), "subject trades on", len({r["day"] for r in rows}), "days;", sum(1 for r in rows if not r["win"]), "lost")
    for h in AG.HORIZONS:
        print(f"\n--- {h} s after entry (trades still open then)")
        b = collections.defaultdict(lambda: [0, 0, 0.0])
        for r in rows:
            x = r["at"].get(h)
            if x is None:
                continue
            k = AG.bucket(x[0], x[1])
            b[k][0] += 1; b[k][1] += r["win"]; b[k][2] += r["ret"]
        for k in AG.BUCKETS:
            n, w, s = b[k]
            if n:
                print(f"  {AG.LABEL[k]:34s} n={n:4d} lost={n - w:4d} won={w:4d}  win {100 * w / n:5.1f} %  avg {s / n:+6.2f} %")
    # split halves by day: does the ordering hold?
    days = sorted({r["day"] for r in rows}); half = days[len(days) // 2]
    for nm, sel in (("first half", lambda r: r["day"] < half), ("second half", lambda r: r["day"] >= half)):
        b = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            if sel(r) and r["at"].get(0) is not None:
                k = AG.bucket(*r["at"][0][:2]); b[k][0] += 1; b[k][1] += r["win"]
        print(nm, {AG.LABEL[k][:18]: (b[k][0], round(100 * b[k][1] / b[k][0], 1)) for k in AG.BUCKETS if b[k][0]})


if __name__ == "__main__":
    main()
