"""1 Dec (late night): the put-call skew lead (entry3.py: the leader wins 60 % when the put 100 points out is dearer
than the call, 42 % when the call is dearer) put to a far larger sample: EVERY book's trades in the doc 119 replay
(26 days, every book every day) and in the live record. Fixed before the result: the same cut (0.06), no tuning.
  1  book by book: in how many books do "puts dearer" trades beat "calls dearer" trades (against a coin's 50 %)
  2  is it the DAY or the MOMENT: the same comparison inside a day (days that have both kinds), and day against day
  3  by side and by expiry / other day, all books pooled, with the number of days behind each figure

    py -3.13 research/losers/entry5.py            -> out/entry5.txt"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = r"D:\ApexOptions"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CUT = 0.06


def load(kind):
    rows = []
    if kind == "replay":
        R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
        files = [(d, os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json")) for d in sorted(R["days"])]
    else:
        files = [(os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))]
    for d, p in files:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for name, b in J.items():
            if not isinstance(b, dict) or not isinstance(b.get("trades"), list) or name.startswith("conductor") or name == "RAW":
                continue
            for t in b["trades"]:
                w = t.get("weather_trig")
                if t.get("exit") is None or not isinstance(w, dict) or not isinstance(w.get("rr100"), (int, float)):
                    continue
                rows.append(dict(day=d, book=name, ret=float(t["ret_pct"]), rr=float(w["rr100"]), side=t.get("rr"),
                                 exp=str(t.get("expiry")) == d, t=float(t.get("trigger_t") or t.get("t_in") or 0)))
    D = pd.DataFrame(rows); D["puts"] = D.rr > CUT
    return D


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    for kind in ("replay", "live"):
        D = load(kind)
        a, b = D[D.puts], D[~D.puts]
        P(""); P(f"{kind.upper()}: {len(D)} trades of {D.book.nunique()} books on {D.day.nunique()} days")
        P(f"  all books pooled: puts dearer {len(a)} trades, {100 * (a.ret > 0).mean():.0f} % won, mean {a.ret.mean():+.2f} % | calls dearer {len(b)} trades, {100 * (b.ret > 0).mean():.0f} % won, mean {b.ret.mean():+.2f} %")
        # 1 book by book
        g = D.groupby("book"); better = worse = bw = ww = 0
        for name, x in g:
            p, c = x[x.puts].ret, x[~x.puts].ret
            if len(p) >= 8 and len(c) >= 8:
                better += p.mean() > c.mean(); worse += p.mean() <= c.mean()
                bw += (p > 0).mean() > (c > 0).mean(); ww += (p > 0).mean() <= (c > 0).mean()
        P(f"  1 book by book (books with 8+ trades of each kind): puts-dearer trades average more in {better} books, less in {worse}; win more often in {bw}, less often in {ww}")
        # 2 day or moment
        dm = D.groupby("day").agg(share=("puts", "mean"), ret=("ret", "mean"), n=("ret", "size"))
        both = [d for d, x in D.groupby("day") if 0.1 < x.puts.mean() < 0.9]
        P(f"  2 the day or the moment: {len(dm)} days; on {int((dm.share >= 0.9).sum())} days nearly every trade had puts dearer (mean of the days' means {dm[dm.share >= 0.9].ret.mean():+.2f} %), "
          f"on {int((dm.share <= 0.1).sum())} days nearly every trade had calls dearer ({dm[dm.share <= 0.1].ret.mean():+.2f} %), {len(both)} days had both kinds")
        up = dn = 0; diffs = []
        for d in both:
            x = D[D.day == d]; p, c = x[x.puts].ret.mean(), x[~x.puts].ret.mean()
            diffs.append(p - c); up += p > c; dn += p <= c
        if diffs:
            P(f"    inside those {len(both)} days: puts-dearer trades did better on {up}, worse on {dn}; middle difference {np.median(diffs):+.2f} points")
        P("    day by day (share of trades with puts dearer, all books' mean result):")
        for d, r in dm.iterrows():
            P(f"      {d}  puts dearer on {100 * r.share:3.0f} % of {int(r.n):5d} trades   mean {r.ret:+6.2f} %")
        # 3 slices
        P("  3 pooled slices (trades, days, % won, mean):")
        for lab, m in (("expiry days, call trades", D.exp & (D.side == "CE")), ("expiry days, put trades", D.exp & (D.side == "PE")),
                       ("other days, call trades", ~D.exp & (D.side == "CE")), ("other days, put trades", ~D.exp & (D.side == "PE"))):
            x = D[m]; p, c = x[x.puts], x[~x.puts]
            P(f"    {lab:26s} puts dearer: {len(p):5d} on {p.day.nunique():2d} days {100 * (p.ret > 0).mean() if len(p) else 0:3.0f} % {p.ret.mean() if len(p) else 0:+6.2f} | calls dearer: {len(c):5d} on {c.day.nunique():2d} days {100 * (c.ret > 0).mean() if len(c) else 0:3.0f} % {c.ret.mean() if len(c) else 0:+6.2f}")
    open(os.path.join(OUT, "entry5.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
