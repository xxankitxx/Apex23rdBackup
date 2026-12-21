"""Step 5: unseen checks, placebo, shadow account, save."""
import json, random, hashlib, statistics as st, time
import side as S
R, K = S.R, S.K
def either(*rules):
    def rule(*a):
        for q in rules:
            m = q(*a)
            if m: return m
        return None
    return rule
CAND = {
 "a05_against_day_60": (S.make(minutes=60, loser_dir=("open", "against")), "After a losing trade that was AGAINST the day (a call lost while the index was below the day's open at its entry, or a put lost while above), the same family takes no trade on that side for 60 minutes. Losses taken WITH the day bring no rest."),
 "a05_two_speed_60_10": (either(S.make(minutes=60, loser_dir=("open", "against")), S.make(minutes=10, loser_dir=("open", "with"))), "Rule 3 at two speeds: loss against the day (index vs day's open at the loser's entry) -> family rests that side 60 minutes; loss with the day -> family rests that side 10 minutes only."),
 "a05_two_speed_60_15": (either(S.make(minutes=60, loser_dir=("open", "against")), S.make(minutes=15, loser_dir=("open", "with"))), "As two-speed 60/10 but 15 minutes after a with-the-day loss."),
 "a05_level_10_60": (S.make(minutes=60, level="wrong", buf=-10), "After a loss the family rests that side for up to 60 minutes, but only while the index is still 10+ points on the wrong side of where it stood when the losing trade was entered."),
 "a05_calls_only_60": (S.make(minutes=60, lost_side="CE"), "Rule 3 only after CALL losses (family, same side, 60 min). Reference for the calls-vs-puts question."),
 "a05_puts_only_60": (S.make(minutes=60, lost_side="PE"), "Rule 3 only after PUT losses (family, same side, 60 min). Reference for the calls-vs-puts question."),
}
REF = {"today's four": None, "rule 3 side that lost 60": R.rest_rule()}
out = {"candidates": {}, "half_counts": {}}
half = set(S.DAYS[:18]); live = set(S.DAYS[-10:]); big = {"2026-10-27", "2026-11-17"}
print("== candidates, live account")
for nm, rl in list(REF.items()) + [(k, v[0]) for k, v in CAND.items()]:
    by, ref, sc = S.score(rl); r = S.row(nm, sc, ref); out["candidates"][nm] = r; print(S.show(r).replace("   ", " "))
    def cnt(sel): return [sum(x["ret_pct"] <= 0 for x in ref if sel(x["day"])), sum(x["ret_pct"] > 0 for x in ref if sel(x["day"]))]
    hc = {"first18": cnt(lambda d: d in half), "last18": cnt(lambda d: d not in half), "live10": cnt(lambda d: d in live), "big_days": cnt(lambda d: d in big),
          "calls": [sum(x["ret_pct"] <= 0 for x in ref if x["side"] == "CE"), sum(x["ret_pct"] > 0 for x in ref if x["side"] == "CE")],
          "puts": [sum(x["ret_pct"] <= 0 for x in ref if x["side"] == "PE"), sum(x["ret_pct"] > 0 for x in ref if x["side"] == "PE")],
          "sum_refused_pct": round(sum(x["ret_pct"] for x in ref), 1), "by_book": {}}
    for x in ref:
        b = hc["by_book"].setdefault(x["book"], [0, 0]); b[x["ret_pct"] > 0] += 1
    out["half_counts"][nm] = hc; print("     refused [losers, winners]:", {k: v for k, v in hc.items()})
    if nm in CAND: R.save(S.HERE, nm, by, CAND[nm][1], ref)
print("\n== shadow account c9s (c20_9s in the Leader's place): same rules")
out["c9s"] = {}
for nm, rl in list(REF.items()) + [(k, v[0]) for k, v in CAND.items()]:
    by, ref, sc = S.score(rl, policy="c9s"); r = S.row(nm, sc, ref); out["c9s"][nm] = r; print(S.show(r).replace("   ", " "))
# choose on one half, read the other, over everything tried
allr = [r for f in ("s2_grid.json", "s4_fine.json") for r in json.load(open(S.HERE + "/" + f)) if r["group"] != "base"]
base = out["candidates"]["today's four"]
print(f"\n== {len(allr)} variants in all. choose on one half, read the other")
def rank(r, k): return 1 + sum(x[k] > r[k] for x in allr)
for a, b in (("first18", "last18"), ("last18", "first18")):
    top = sorted(allr, key=lambda r: -r[a])[:10]
    beat = sum(r[b] > base[b] for r in top)
    print(f" top 10 by {a}: {beat} of 10 beat today's four on {b}; the single best ('{top[0]['name']}') has {b} {S.cr(top[0][b])} vs four {S.cr(base[b])}")
    out[f"top10_{a}_read_{b}"] = {"beat_four": beat, "best": top[0]["name"], "best_other_half": top[0][b]}
out["share_beating_four"] = {k: round(sum(r[k] > base[k] for r in allr) / len(allr), 3) for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs")}
print(" share of all variants beating today's four:", out["share_beating_four"])
for fam_, sel in (("rule 3 by minutes", lambda r: r["group"] == "F rule3"), ("against open by minutes", lambda r: r["group"] == "F against open"),
                  ("two-speed", lambda r: r["group"] == "T two-speed"), ("level-10 by minutes", lambda r: r["group"] == "F level-10")):
    rs = [r for r in allr if sel(r)]
    for a, b in (("first18", "last18"), ("last18", "first18")):
        t = max(rs, key=lambda r: r[a]); print(f" {fam_}: best on {a} = '{t['name']}' -> {b} {S.cr(t[b])} (four {S.cr(base[b])}), rank {1 + sum(x[b] > t[b] for x in rs)} of {len(rs)} on {b}")
        out[f"{fam_}|choose {a}"] = {"picked": t["name"], b: t[b], "rank_other": 1 + sum(x[b] > t[b] for x in rs), "of": len(rs)}
# random placebo: turn away each otherwise-accepted trade with a fixed chance
print("\n== random placebo (turn trades away by coin, no reason)")
def coin(seed, p):
    def rule(day, trig, m, t, closed, ctx):
        h = int(hashlib.md5(f"{seed}|{day}|{m['book']}|{t['t_in']}".encode()).hexdigest()[:8], 16) / 0xffffffff
        return "coin" if h < p else None
    return rule
for p, lab in ((0.03, "about 8 refusals"), (0.07, "about 19 refusals")):
    res = []
    for seed in range(120):
        by, ref, sc = S.score(coin(seed, p)); res.append((sc["all36"]["end_rs"], len(ref), sum(x["ret_pct"] <= 0 for x in ref), sc["live10"]["end_rs"], sc["real_costs"]["end_rs"]))
    e = sorted(x[0] for x in res); n = len(e)
    d = {"runs": n, "mean_refused": round(st.mean(x[1] for x in res), 1), "loser_share_of_refused": round(sum(x[2] for x in res) / max(1, sum(x[1] for x in res)), 3),
         "all36_p10": e[n // 10], "all36_median": e[n // 2], "all36_p90": e[9 * n // 10], "share_above_four": round(sum(x > base["all36"] for x in e) / n, 3),
         "share_above_100cr": round(sum(x > 100e7 for x in e) / n, 3), "share_above_148cr": round(sum(x > 148.8e7 for x in e) / n, 3),
         "share_zero_winners_refused": round(sum(x[1] == x[2] for x in res) / n, 3),
         "share_live_above_four": round(sum(x[3] > base["live10"] for x in res) / n, 3), "share_costs_above_1.8cr": round(sum(x[4] > 1.8e7 for x in res) / n, 3)}
    out["placebo " + lab] = d; print(" ", lab, d)
json.dump(out, open(S.HERE + "/s5_checks.json", "w"), indent=1, default=str)
