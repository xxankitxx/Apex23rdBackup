"""How far ahead of the laptop's clock were the exchange's trade stamps? From the half-second futures readings (fut_day.py).
   py -3.13 -B ahead.py"""
import json, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
for dd in ("23", "24"):
    F = json.load(open(os.path.join(HERE, f"fut_{dd}.json"))); at, base = F["at"], F["from"]
    n = Counter(); spells = []; run = 0; hours = Counter()
    for k, g in enumerate(at):
        if not g: continue
        n["all"] += 1; a = -g[5]
        if a > 0: n["ahead"] += 1
        if a > 2:
            n["over 2 s"] += 1; run += 1; h = int((base + k / 2) // 1800); hours[f"{h // 2:02d}:{h % 2 * 3}0"] += 1
        elif run: spells.append(run / 2); run = 0
        n["furthest"] = max(n["furthest"], a)
    print(dd, "Dec: half seconds", n["all"], "| stamp ahead", n["ahead"], "| more than 2 s ahead", n["over 2 s"], "in", len(spells), "spells, longest", max(spells or [0]), "s | furthest", round(n["furthest"], 2), "s |", dict(hours))
