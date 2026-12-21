"""a10 audit, part 5: placebo summary, neighbours of 60 minutes, deterministic contrasts (rest after a WIN / after ANY trade), saves."""
from common10 import *
out = {"placebo": {}, "neighbours": [], "contrasts": []}
for ver in ("side", "either"):
    for kind in ("any", "fam", "near", "rest"):
        fn = os.path.join(HERE, f"placebo_{kind}_{ver}.json")
        if not os.path.exists(fn): continue
        r = json.load(open(fn, encoding="utf-8")); r.pop("rows")
        out["placebo"][f"{kind}_{ver}"] = r; q = r["placebo_5_25_50_75_95"]
        print(f"{ver:6s} {kind:5s} draws {r['draws']:5d} | placebo money median {q['end'][2]/1e7:7.1f} cr (5%-95%: {q['end'][0]/1e7:.1f}-{q['end'][4]/1e7:.1f}) beat today in {r['draws_beating_base_pct']} % | real rule beats {r['real_beats_pct_of_draws']['end']} % of draws on money, "
              f"{r['real_beats_pct_of_draws']['nobig']} % without big days, {r['real_beats_pct_of_draws']['live']} % live, {r['real_beats_pct_of_draws']['costs']} % costs | fewer losers than {r['real_fewer_losers_than_pct']} %, lower loser share than {r['real_lower_loser_share_than_pct']} % | placebo losers median {q['lost'][2]} | refused-loser share: real {r['real']['ref_l']}/{r['real']['ref']}, placebo median {q['ref_lshare'][2]:.2f}, real above {r['real_refused_loser_share_higher_than_pct']} %")


def rest_generic(minutes, same_side, trigger):
    def rule(day, trig, m, t, closed, ctx):
        f = R.fam(m["book"])
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * minutes: break
            p = x.get("pnl_rs") or 0
            if (trigger == "any" or (trigger == "loss" and p <= 0) or (trigger == "win" and p > 0)) and R.fam(x["src"]) == f and (not same_side or x["rr"] == t["rr"]):
                return "rest"
        return None
    return rule


def row(name, rule):
    by, ref = R.run(rule); sc = K.evaluate(by); a = sc["all36"]
    r = {"name": name, "lost": a["lost"], "trades": a["trades"], "end_rs": a["end_rs"], "fall": a["deepest_fall_pct"], "live": sc["live10"]["end_rs"], "first18": sc["first18"]["end_rs"], "last18": sc["last18"]["end_rs"],
         "no_big_days": sc["no_big_days"]["end_rs"], "real_costs": sc["real_costs"]["end_rs"], "real_costs_live": sc["real_costs_live10"]["end_rs"], "refused": len(ref), "refused_losers": sum(x["ret_pct"] <= 0 for x in ref), "refused_winners": sum(x["ret_pct"] > 0 for x in ref)}
    print(f"{name:34s} L{r['lost']:4d}/{r['trades']:3d}  Rs {r['end_rs']/1e7:8.2f} cr  live {r['live']:>9,}  first18 {r['first18']/1e5:7.1f} L  last18 {r['last18']/1e5:7.1f} L  no big {r['no_big_days']/1e5:7.1f} L  costs {r['real_costs']/1e5:6.1f} L  fall {r['fall']:6.1f}  refused {r['refused']} ({r['refused_losers']} L, {r['refused_winners']} W)")
    return r, by, ref


print("\nneighbours of 60 minutes")
out["neighbours"].append(row("today's four", None)[0])
for same in (True, False):
    for mins in (15, 30, 45, 50, 55, 60, 65, 70, 75, 90, 120, 180, 400):
        out["neighbours"].append(row(f"rest {mins} min, {'side that lost' if same else 'either side'}", rest_generic(mins, same, "loss"))[0])
print("\ncontrasts: same 60-minute family rest, started by something else")
for same in (True, False):
    for trg in ("loss", "win", "any"):
        out["contrasts"].append(row(f"60 min after a {trg.upper()}, {'same side' if same else 'either side'}", rest_generic(60, same, trg))[0])
# by family: the side rule applied to one family only
print("\nrule 3 (side that lost) on one family only")
out["one_family"] = []
for f in ("Leader", "noise_brk", "Pullback", "Opening range"):
    base = rest_generic(60, True, "loss")
    out["one_family"].append(row(f"only {f}", (lambda f: lambda day, trig, m, t, closed, ctx: base(day, trig, m, t, closed, ctx) if R.fam(m["book"]) == f else None)(f))[0])
# saves
b0, _ = R.run(None); R.save(HERE, "a10_todays_four", b0, "Today's four books, no rule (the comparison).", [])
by, ref = R.run(SIDE); R.save(HERE, "a10_rule3_side_that_lost", by, "Rule 3 as in docs/136: after an account loss the family gives no same-side trade for 60 minutes. Audited, not changed.", ref)
by, ref = R.run(EITHER); R.save(HERE, "a10_rule3_either_side", by, "Rule 3 as in docs/136: after an account loss the family gives no trade on either side for 60 minutes. Audited, not changed.", ref)
by, ref = R.run(rest_generic(60, True, "any")); R.save(HERE, "a10_contrast_rest_after_any_trade_same_side", by, "Contrast, not a proposal: the same 60-minute same-side family rest after EVERY account trade, won or lost.", ref)
by, ref = R.run(rest_generic(60, True, "win")); R.save(HERE, "a10_contrast_rest_after_a_win_same_side", by, "Contrast, not a proposal: the same 60-minute same-side family rest after a WINNING account trade.", ref)
dump("final.json", out)
