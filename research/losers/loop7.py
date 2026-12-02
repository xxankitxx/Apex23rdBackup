"""1 Dec (late night), loop 9: the same-side rule on FOUR YEARS (984 sessions, 1-minute bars, model option; the
14 Nov lab, data/research/14nov/work/h1). The largest sample there is, and none of it was used to find the rule.
Days from 19 Oct 2026 (the recorded window) are left out. Each day from 100, all-in.

    py -3.13 research/losers/loop7.py            -> out/loop7.txt"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

H1 = os.path.join(L3.ROOT, "data", "research", "14nov", "work", "h1")


def rows_of(d):
    by = {}
    for r in d.sort_values(["day", "b_in"]).to_dict("records"):
        by.setdefault(r["day"], []).append(dict(side=r["side"], ret=float(r["ret"]), peak=r.get("peak"),
                                                 i_in=int(r["b_in"]) * 60, i_out=int(r["b_out"]) * 60, dte=int(r["dte"])))
    return by


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    C = pd.read_parquet(os.path.join(H1, "composite.parquet")); F = pd.read_parquet(os.path.join(H1, "four_years.parquet"))
    sets = {"the pattern (1-minute version of the leader)": C[C.set == "pattern alone"]}
    # four_years.parquet's variants are NOT used: each holds 190-520 doubled trades (same day, minute and side), and
    # the rule would be credited for dropping the copies. composite's "pattern alone" is a one-position sequence.
    for k, d in sets.items():
        d = d[d.day < L3.WINDOW_FROM]
        by = rows_of(d)
        P(""); P(f"{k}: {len(by)} days, {d.day.min()} to {d.day.max()}")
        P("  group                 days  | as it is: trades losing  day sum | same-side rule: trades losing  day sum | change   days better/worse")
        groups = {"all days": lambda dd, rows: True, "expiry days": lambda dd, rows: rows[0]["dte"] == 0,
                  "other days": lambda dd, rows: rows[0]["dte"] != 0}
        for y in sorted({x[:4] for x in by}):
            groups[y] = (lambda dd, rows, y=y: dd[:4] == y)
        for g, f in groups.items():
            a = b = na = nb = la = lb = n = up = dn = 0
            for dd, rows in by.items():
                if not f(dd, rows):
                    continue
                t1 = L3.filt(rows, L3.r_live); pa, pb = L3.day_pct(rows), L3.day_pct(t1)
                n += 1; a += pa; b += pb; na += len(rows); nb += len(t1)
                la += sum(t["ret"] <= 0 for t in rows); lb += sum(t["ret"] <= 0 for t in t1)
                up += pb > pa + 0.05; dn += pb < pa - 0.05
            P(f"  {g:20s} {n:5d}  |          {na:6d} {la:6d} {a:+9.1f} |                {nb:6d} {lb:6d} {b:+9.1f} | {b - a:+8.1f}   {up}/{dn}")
    open(os.path.join(L3.OUT, "loop7.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
