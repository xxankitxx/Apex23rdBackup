import json, os, time, lib as B
R = B.R; t0 = time.time()
ALL = []
for f in ("s1_length.json", "s3_sweeps.json", "s4_other.json", "s5_more.json"):
    for r in json.load(open(os.path.join(B.HERE, f))):
        r.setdefault("group", "length"); ALL.append(r)
real = [r for r in ALL if not r["group"].startswith("placebo") and r["name"] != "no rule"]
base = [r for r in ALL if r["name"] == "no rule"][0]
print("variants (not placebo):", len(real), " placebo runs:", sum(r["group"].startswith("placebo") for r in ALL))
res = {"no_rule": base, "choose": []}
def rank(S, key, r): return 1 + sum(x[key] > r[key] for x in S)
def choose(label, S):
    for a, b in (("first18", "last18"), ("last18", "first18")):
        best = max(S, key=lambda r: r[a]); top5 = sorted(S, key=lambda r: -r[a])[:5]
        beat = sum(r[b] > base[b] for r in top5)
        line = {"set": label, "n": len(S), "chosen_on": a, "winner": best["name"], "its_" + a: best[a], "its_" + b: best[b], "no_rule_" + b: base[b],
                "rank_on_" + b: rank(S, b, best), "top5_beating_no_rule_on_" + b: beat, "share_of_set_beating_no_rule_on_" + b: round(sum(r[b] > base[b] for r in S) / len(S), 2)}
        res["choose"].append(line)
        print(f"{label:28s} n={len(S):3d} chosen on {a}: {best['name'][:30]:30s} {a} {best[a]/1e7:6.2f}cr -> {b} {best[b]/1e7:6.2f}cr (no rule {base[b]/1e7:5.2f}); rank {line['rank_on_'+b]:3d}; top5 beating no rule: {beat}/5; whole set beating: {line['share_of_set_beating_no_rule_on_'+b]}")
choose("clock, side that lost", [r for r in ALL if r["group"] in ("length", "fine") and r["name"].startswith("side")])
choose("clock, either side", [r for r in ALL if r["group"] == "length" and r["name"].startswith("either")])
choose("one family only", [r for r in ALL if r["group"] in ("one_family", "leader_fine")])
choose("family mix", [r for r in ALL if r["group"] in ("mix", "one_differs")])
choose("expiry vs other", [r for r in ALL if r["group"] == "expiry"])
choose("index move", [r for r in ALL if r["group"] in ("move", "move_cap", "move_floor", "with_cap", "with_cap_leader")])
choose("signals skipped", [r for r in ALL if r["group"] == "skip"])
choose("everything", real)
# rank agreement between halves
import statistics
def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); rk = [0] * len(v)
    for p, i in enumerate(o): rk[i] = p
    return rk
a, b = ranks([r["first18"] for r in real]), ranks([r["last18"] for r in real])
res["rank_agreement_first18_last18"] = round(statistics.correlation(a, b), 2); print("rank agreement first18 vs last18 over all variants:", res["rank_agreement_first18_last18"])
# finalists
def only(fams, rule):
    return lambda day, trig, m, t, closed, ctx: rule(day, trig, m, t, closed, ctx) if B.fam(m["book"]) in fams else None
FIN = [
 ("r3_side60_reference", B.timed(60, True), "Reference (the 15 Dec rule): 60 min rest for the family, only the side that lost."),
 ("r3_leader_only_60", B.timed(lambda d, f: 60 if f == "Leader" else 0, True), "Only the Leader rests: 60 min, only the side that lost. The other three families never rest."),
 ("r3_leader60_breakout15", B.timed(lambda d, f: {"Leader": 60, "Breakout": 15}.get(f, 0), True), "Leader rests 60 min, Breakout 15 min, side that lost. Pullback and Opening range never rest."),
 ("r3_side60_early_release_25pts", B.moved(25, True, "with", cap_min=60), "60 min rest, side that lost, all families; the rest ends early once the index has moved 25 points the trade's way (up for a call, down for a put) from where it stood when the losing trade closed."),
 ("r3_side62", B.timed(62, True), "62 min rest, side that lost (top of the 55-79 min shelf)."),
 ("r3_side75_longer", B.timed(75, True), "75 min rest, side that lost: fewer losers still, but starts turning away big winners."),
]
print(R.ACCTS)
res["finalists"] = []; res["shadow_accounts"] = []
pol = ["c9s", "cxe", "ts", "candidate"]
basepol = {}
for p in pol:
    try:
        by, _ = R.run(None, policy=p); sc = R.K.evaluate(by); basepol[p] = sc
    except Exception as e:
        print("policy", p, "failed", e)
for nm, rule, how in FIN:
    o, by, ref = B.row(nm, rule, how); R.save(B.HERE, nm, by, how, ref); res["finalists"].append(o); print(B.show(o))
    for p in basepol:
        by2, ref2 = R.run(rule, policy=p); sc = R.K.evaluate(by2); b0 = basepol[p]
        rr = {(r["day"], r["time"], r["book"], r["side"], r["ret_pct"]) for r in ref2}
        row = {"rule": nm, "account": p, "no_rule_lost": b0["all36"]["lost"], "no_rule_trades": b0["all36"]["trades"], "no_rule_all36": b0["all36"]["end_rs"],
               "lost": sc["all36"]["lost"], "trades": sc["all36"]["trades"], "all36": sc["all36"]["end_rs"], "no_rule_live10": b0["live10"]["end_rs"], "live10": sc["live10"]["end_rs"],
               "no_rule_no_big": b0["no_big_days"]["end_rs"], "no_big": sc["no_big_days"]["end_rs"], "ref_losers": sum(k[4] <= 0 for k in rr), "ref_winners": sum(k[4] > 0 for k in rr)}
        res["shadow_accounts"].append(row)
        print(f"    account {p:12s}: no rule L{row['no_rule_lost']}/{row['no_rule_trades']} {B.cr(row['no_rule_all36'])} -> L{row['lost']}/{row['trades']} {B.cr(row['all36'])} | live {B.cr(row['no_rule_live10'])} -> {B.cr(row['live10'])} | nobig {B.cr(row['no_rule_no_big'])} -> {B.cr(row['no_big'])} | refused L{row['ref_losers']} W{row['ref_winners']}")
json.dump(res, open(os.path.join(B.HERE, "s6_checks.json"), "w"), indent=1, default=str)
print(round(time.time() - t0), "s")
