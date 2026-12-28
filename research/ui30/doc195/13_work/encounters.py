"""End of section 5.3, written from its description: in the saved futures readings, how often did price come from 2.5 widths away
(within 120 s) to inside a fixed band of a printed level, and what followed? Settings tried: 2 bands x 3 longest allowed holes.
   py -3.13 -B encounters.py"""
import csv, gzip, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda x: None if x in ("", None) else float(x)
days = {}
for dd in ("23", "24"):
    days[dd] = [(F(r["at"]), r["held"] == "1", r["worker"], F(r["fut"]),
                 {"sup": (F(r["sup_level"]), r["sup_found"], F(r["sup_strength"])), "res": (F(r["res_level"]), r["res_found"], F(r["res_strength"]))})
                for r in csv.DictReader(gzip.open(os.path.join(HERE, f"ex_{dd}.csv.gz"), "rt")) if r["halted"] != "1" and r["fut"] != ""]
for band in (1.5, 3.0):
    for hole in (2.5, 6.0, 12.0):
        res, strengths, flat, by_day, n = Counter(), [], Counter(), Counter(), 0
        for dd, rows in days.items():
            away, rest = {}, {}
            for i, (t, held, worker, px, lv) in enumerate(rows):
                for side, sign in (("sup", 1), ("res", -1)):
                    level, found, strength = lv[side]
                    if level is None or strength is None: continue
                    me = (worker, side, level, found); d = (px - level) * sign / band
                    if d >= 2.5: away[me] = t
                    if not 0 <= d <= 1 or t - away.get(me, -1e9) > 120 or t < rest.get(me, 0): continue
                    away.pop(me); rest[me] = t + 90
                    out, prev = "censored", t
                    for t2, h2, w2, p2, _ in rows[i + 1:]:
                        if w2 != worker or t2 - prev > hole: break
                        if t2 - t > 90: out = "undecided"; break
                        prev = t2; d2 = (p2 - level) * sign / band
                        if d2 >= 2.5: out = "held"; break
                        if d2 <= -2: out = "broke"; break
                    res[out] += 1; strengths.append(strength); by_day[dd] += 1; flat["flat" if not held else "held", out] += 1
        print(f"band {band} points, longest hole {hole:g} s: {sum(res.values())} encounters", dict(res), "| lowest strength", min(strengths),
              "| while flat", sum(v for k, v in flat.items() if k[0] == "flat"), "of them censored", flat["flat", "censored"], "| a day", dict(by_day))
