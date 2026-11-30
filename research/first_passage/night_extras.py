"""29 Nov: three extra readings of the overnight replay, from out/night_report.json (written by night_report.py).

1. What each entry the account's rule refused went on to do in its own book (the book still took the trade).
2. Replay against the live account on the days both exist, with and without the one outlier day.
3. Replay against doc 117's version A (the recorded book trades put through the account rule) on the common days.

    py -3.13 research/first_passage/night_extras.py"""
import json
import os
import statistics

OUT = os.path.join(r"D:\ApexOptions", "research", "first_passage", "out")
NAMES = {"apex_edge": "pullback", "spot_orb45": "ORB"}


def secs(x):
    h, m, s = (int(v) for v in str(x).split(":"))
    return 3600 * h + 60 * m + s


def main():
    J = json.load(open(os.path.join(OUT, "night_report.json"), encoding="utf-8"))
    q = set(J["quarantined"])
    R = {d: v for d, v in J["days"].items() if d not in q}

    print("1. Entries the account's rule refused, and what the book's own trade then did")
    rows, missing = [], 0
    for d in sorted(R):
        for e in R[d]["blocks"]:
            cand = [t for t in R[d]["books"][e["book"]]["trades"] if abs(secs(t["time_in"]) - secs(e["time"])) <= 5]
            if not cand:
                missing += 1
                print(f"    {d} {e['time']} {NAMES[e['book']]}: no trade of the book within 5 s (not counted below)")
                continue
            t = cand[0]
            kind = e["why"].split("(")[1].split(":")[0]
            rows.append((kind, t["ret_pct"]))
            print(f"    {d} {e['time']} {NAMES[e['book']]:8s} {kind:36s} book's trade {t['ret_pct']:+6.1f} %  {t['reason'].split(' (')[0][:30]}")
    for kind in sorted({k for k, _ in rows}) + ["ALL"]:
        r = [x for k, x in rows if kind in (k, "ALL")]
        print(f"  {kind}: {len(r)} refused; {sum(x > 0 for x in r)} would have won, {sum(x < 0 for x in r)} would have lost; "
              f"sum {sum(r):+.1f} %, mean {statistics.mean(r):+.2f} %; of them >= +19.5 %: {sum(x >= 19.5 for x in r)}, "
              f"<= -8 %: {sum(x <= -8 for x in r)}")
    print(f"  refusals with no matching book trade: {missing}")
    print("  (Each refused trade is judged alone. Refusing it also left the account free for a later entry, which this does not value.)")

    print("\n2. Replay (27 Nov pool and rule on every day) against what the live account did")
    live = {d: v for d, v in J["live"].items() if v and d in R}
    for label, days in (("all days both exist", sorted(live)), ("without 17 Nov (live +281 %)", [d for d in sorted(live) if d != "2026-11-17"])):
        a = [R[d]["books"]["conductor"]["day_pct"] for d in days]
        b = [live[d]["day_pct"] for d in days]
        print(f"  {label}: {len(days)} days; replay sum {sum(a):+.1f}, median {statistics.median(a):+.1f}, up {sum(x > 0 for x in a)}, "
              f"down {sum(x < 0 for x in a)}; live sum {sum(b):+.1f}, median {statistics.median(b):+.1f}, up {sum(x > 0 for x in b)}, "
              f"down {sum(x < 0 for x in b)}; replay ahead on {sum(x > y for x, y in zip(a, b))} days")
    print(f"  live trades on those days: {sum(v['n'] for v in live.values())}; replay trades: "
          f"{sum(len(R[d]['books']['conductor']['trades']) for d in live)}")

    print("\n3. Replay against doc 117 version A (recorded book trades through the same rule)")
    try:
        A = json.load(open(os.path.join(OUT, "all_days.json"), encoding="utf-8"))["out"]["A"]
    except (OSError, ValueError, KeyError):
        A = {}
    common = [d for d in sorted(R) if d in A]
    a = [R[d]["books"]["conductor"]["day_pct"] for d in common]
    b = [A[d]["ret_day_pct"] for d in common]
    gaps = sorted(((x - y, d) for x, y, d in zip(a, b, common)))
    print(f"  {len(common)} common days: replay sum {sum(a):+.1f}, doc 117 sum {sum(b):+.1f}; replay trades "
          f"{sum(len(R[d]['books']['conductor']['trades']) for d in common)}, doc 117 trades {sum(A[d]['n'] for d in common)}; "
          f"same sign on {sum((x > 0) == (y > 0) and (x < 0) == (y < 0) for x, y in zip(a, b))} days; within 5 points on "
          f"{sum(abs(x - y) <= 5 for x, y in zip(a, b))} days")
    print("  largest gaps (replay minus doc 117): " + ", ".join(f"{d} {g:+.1f}" for g, d in gaps[:3] + gaps[-3:]))
    print(f"  days in the replay that doc 117 did not have: {[d for d in sorted(R) if d not in A]}")


if __name__ == "__main__":
    main()
