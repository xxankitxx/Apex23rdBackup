"""29 Nov: does the replay reproduce itself? The four tapes that were run twice (today28_v1_<day> under commit 636a777,
today28_<day> under e63b1a0; the code differs only in the reach card and screen text) compared trade for trade, for
the account and the two source books. Also re-adds the report's headline from night_days.md as an independent check.

    py -3.13 research/first_passage/night_compare.py"""
import json
import os

ROOT = r"D:\ApexOptions"
BATCH = os.path.join(ROOT, "data", "replay", "batch")
OUT = os.path.join(ROOT, "research", "first_passage", "out")
DAYS = ("2026-10-19", "2026-10-21", "2026-11-26", "2026-11-27")
BOOKS = ("conductor", "apex_edge", "spot_orb45")
FIELDS = ("time_in", "time_out", "key", "entry", "exit", "lots", "pnl_rs", "reason", "src")


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    return json.loads(raw)


def main():
    worst = 0
    for d in DAYS:
        a = load(os.path.join(BATCH, f"today28_v1_{d}", "paper", f"{d}.json"))
        b = load(os.path.join(BATCH, f"today28_{d}", "paper", f"{d}.json"))
        every = sorted(k for k in set(a) | set(b) if isinstance(a.get(k), dict) and isinstance(a[k].get("trades"), list)
                       or isinstance(b.get(k), dict) and isinstance(b[k].get("trades"), list))
        diff_books = []
        for k in every:
            ta = [[t.get(f) for f in FIELDS] for t in (a.get(k) or {}).get("trades") or []]
            tb = [[t.get(f) for f in FIELDS] for t in (b.get(k) or {}).get("trades") or []]
            if ta != tb or (a.get(k) or {}).get("capital") != (b.get(k) or {}).get("capital"):
                diff_books.append(k)
        print(f"{d}: {len(every)} books with trades compared (every field of {FIELDS}); books that differ: "
              f"{len(diff_books)} {diff_books[:12]}")
        for k in BOOKS:
            ta, tb = a[k]["trades"], b[k]["trades"]
            print(f"    {k}: old {len(ta)} trades, capital {a[k]['capital']:,.2f}; new {len(tb)} trades, capital {b[k]['capital']:,.2f}")
            for i in range(max(len(ta), len(tb))):
                x = [ta[i].get(f) for f in FIELDS] if i < len(ta) else None
                y = [tb[i].get(f) for f in FIELDS] if i < len(tb) else None
                if x != y:
                    print(f"        trade {i + 1} differs:\n          old {x}\n          new {y}")
        worst = max(worst, len(diff_books))

    # independent re-add of the headline from the written table
    rows = [r.split("|") for r in open(os.path.join(OUT, "night_days.md"), encoding="utf-8").read().splitlines()[2:]]
    good = [r for r in rows if "not counted" not in r[1] and "NOT FINISHED" not in r[1]]
    pct = [float(r[6]) for r in good]
    print(f"\nre-added from night_days.md: {len(good)} counted days, trades {sum(int(r[2]) for r in good)}, won "
          f"{sum(int(r[3]) for r in good)}, lost {sum(int(r[4]) for r in good)}, refused {sum(int(r[5]) for r in good)}, "
          f"day % sum {sum(pct):+.1f}, up {sum(p > 0 for p in pct)}, down {sum(p < 0 for p in pct)}")
    tr = open(os.path.join(OUT, "night_trades.md"), encoding="utf-8").read().splitlines()[2:]
    print(f"night_trades.md rows: {len(tr)} (includes the quarantined day's trades)")
    return worst


if __name__ == "__main__":
    main()
