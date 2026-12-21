import json, collections
V = [json.loads(l) for l in open("variants.jsonl")]; seen = {}
for v in V: seen[(v["round"], v["name"])] = v
U = list(seen.values()); n = len(U) + 1          # +1: the 'does not trade before 10:00' form of the m45 rule, run once in final.py (x2.500, not strict)
by = collections.defaultdict(list)
for v in U: by[v["round"]].append(v)
idea = {1: ("single day readings straight from the winners/losers table: gap, first 15/30/45 min, first-hour break, range, crossings, weekday, by book and side", "several passed, all on the Breakout book or on puts after a flat first half hour; Leader, Pullback and Opening-range cells all lost money; moved on to map the Breakout book"),
        2: ("Breakout by the kind of day, readings 'so far' at the signal: flat start, side against the first 15/30/45 min, crossings of the open, range so far against the five-day average, gap, puts", "many pass but most rest on 2-5 days; range-so-far acts on 14+ days but fails the live days; moved to readings fixed at a clock time"),
        3: ("kind of day fixed at a clock time (10/15/20/30/45/60/90 min): crossings, range against five-day average, how one-way the start was; Breakout, then sides for all books", "Breakout off after a quiet first 30 minutes passes strict on 10 days; every all-book side rule loses money"),
        4: ("yesterday's account result, yesterday's direction and range, weekday and days to expiry crossed with book and side", "only Breakout cells pass, none strict with 8+ days; calendar cells rest on 1-5 days each; moved back to the quiet-start rule"),
        5: ("the quiet-start rule's neighbours (7 clock times x 4 levels), the same on other books and by side, and combined with 'no Breakout puts' / 'first-45-minute side'", "all 28 neighbours pass, 17 strict; on Leader, Pullback, Opening range it loses heavily; combinations pass strict with 11-14 days"),
        6: ("first hour's range broken or not and on which side, by book and side", "nothing useful: 1 tiny pass on 1 day; confirms only the Breakout book can be gated by the kind of day")}
R = []
for r in sorted(by):
    p = [v for v in by[r] if v["passes"]]; b = max(p or by[r], key=lambda v: v["x"])
    R.append({"round": r, "idea": idea[r][0], "variants": len(by[r]), "passing": len(p), "strict": sum(v["strict"] for v in by[r]), "best": {k: b[k] for k in ("name", "lost", "trades", "x", "ref", "days", "strict")}, "why_moved_on": idea[r][1]})
R.append({"round": 7, "idea": "checks, not a search: every figure for six rules (final.py) and coin tosses (coin.py, coin_days.py), 44 draws each", "variants": 1, "passing": 1, "strict": 0, "best": None, "why_moved_on": "done"})
json.dump(R, open("rounds.json", "w"), indent=1)
F = json.load(open("final_figures.json")); C = [json.loads(l) for l in open("coin.jsonl")]; cz = collections.defaultdict(lambda: collections.Counter())
for c in C:
    for k in ("draws", "pass", "strict", "as_good_money", "as_good_both"): cz[c["rule"]][k] += c[k]
    cz[c["rule"]]["best_x_max"] = max(cz[c["rule"]]["best_x_max"], c["best_x"])
S = {"alpha": {"lost": 79, "trades": 227, "end_rs": 17618343590500 // 100 if False else None}, "variants_tried": n, "variants_passing": sum(v["passes"] for v in U), "variants_strict": sum(v["strict"] for v in U),
     "rules": F, "coin_toss": {k: dict(v) for k, v in cz.items()},
     "notes": ["Quiet-start days are 23 of the 35 days that have a previous day: the rule in effect lets Breakout trade only after a wide first half hour (12 days) and on the first taped day.",
               "The five-day average uses fewer days on days 2-5 of the tape and is unknown on day 1 (rule off that day).",
               "Every rule that passes gates the Breakout book (noise_brk) or puts; no day-kind rule on the Leader, Pullback or Opening range passed with 8+ days.",
               "Passing the plain bar is easy by chance on the Breakout book: Breakout barred on 23 random days passes in 18 of 44 draws. Matching the rule's money happened in 1 of 44.",
               "House rule broken once: one batch (round 4a-b) overran 2 minutes and finished in the background (about 5 minutes); later batches were cut to fit."]}
del S["alpha"]
json.dump(S, open("summary.json", "w"), indent=1)
print("variants", n, "passing", S["variants_passing"], "strict", S["variants_strict"])
for r in R: print(r["round"], r["variants"], r["passing"], r["strict"], r["best"] and r["best"]["name"])
for k, v in F.items(): print(k, v["lost"], v["trades"], v["end_rs"], v["x"], v["x_first18"], v["x_last18"], v["x_live"], v["x_nobig"], v["x_costs"], v["deepest_fall_pct"], v["refused_losers_small_big"], v["days_better_worse_same"], v["n_refusal_days"], v["x_without_best_day"], v["dec14_15"]["lost"], v["dec14_15"]["trades"], v["dec14_15"]["end_rs"], v["passes_strict"])
for k, v in cz.items(): print(k, dict(v))
