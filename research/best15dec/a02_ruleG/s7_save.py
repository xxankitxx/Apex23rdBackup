import g2, json, os
BK = g2.BK; NW = lambda m: {"mins": m, "mode": "nowin"}
RULES = [
 ("bg_plain", {"mins": 60}, {"mins": 30}, "B + G as it stands: Leader rests 60 min on the side that lost; one family loses twice running (adjacent trades), all rest 30 min"),
 ("bg_p1_40_p2_30_lossbetween", {"mins": 40}, NW(30), "B + Leader rests 40 min on the side that lost + a family's last two trades both lost with no winning trade between (another family's loss may sit between): all rest 30 min"),
 ("bg_p1_60_p2_30_lossbetween", {"mins": 60}, NW(30), "B + G with part 2 also firing when another family's LOSS sits between the family's two losses (a win between still resets)"),
 ("bg_p1_60_p2_40_lossbetween", {"mins": 60}, NW(40), "as bg_p1_60_p2_30_lossbetween with a 40 minute rest for all: the version that turns away the most losers with no win of 20 %+ refused"),
 ("b_part2_only_30", None, {"mins": 30}, "B + part 2 alone (no Leader rest at all)"),
 ("b_part1_only_60", {"mins": 60}, None, "B + part 1 alone (no rest after two losses running)"),
]
keyf = lambda x: (x["src"], round(float(x["t_in"])))
runs = {}
for name, p1, p2, how in RULES:
    r, by, ref = g2.row(name, p1, p2, keep=True); g2.show(r); BK.save(g2.HERE, name, by, how, ref); runs[name] = (by, ref)
b0 = runs["bg_plain"][0]; diff = {}
for name in ("bg_p1_40_p2_30_lossbetween", "bg_p1_60_p2_30_lossbetween", "bg_p1_60_p2_40_lossbetween"):
    by = runs[name][0]; d = []
    for day in BK.K.DAYS:
        a = {keyf(x): x for x in b0[day]}; b = {keyf(x): x for x in by[day]}
        for k in sorted(set(a) ^ set(b), key=lambda k: k[1]):
            x = a.get(k) or b.get(k)
            d.append({"day": day, "in": "plain B+G only" if k in a else "this rule only", "book": x["src"], "side": x["rr"], "time": x["time_in"], "ret_pct": round(x["ret_pct"], 1)})
    diff[name] = d; print(name); [print("  ", x) for x in d]
json.dump(diff, open(os.path.join(g2.HERE, "diff_vs_bg.json"), "w"), indent=1)
