"""15 Dec 2026 (owner): conductor_alpha (doc 142) + no same-side trade for 5/10/15 minutes after booking a profit.
Read-only. Writes afterwin.json and awcards/<name>.json.   py -3.13 research/best15dec/afterwin.py"""
import io, json, os, sys, contextlib
sys.argv = sys.argv[:1]
import bkit as BK, bverify as V
with contextlib.redirect_stdout(io.StringIO()):
    import twodays as TD                                  # adds 14 and 15 Dec (live records) to the day table
import flat as FLT
K, fam, loss = BK.K, BK.fam, BK.loss; HERE = os.path.dirname(os.path.abspath(__file__)); SPEC, ALPHA = FLT.ACC["top"]; NEW = TD.NEW


def after_win(mins, who="all", least=0.0):
    """no trade on a side for `mins` minutes after the account closed a winning trade on that side.
    who: 'all' = every book is held back; 'book' = only the book that won; 'others' = only the other books."""
    def rule(day, trig, m, t, closed, ctx):
        for x in closed:
            g = 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)
            if g > least and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * mins:
                if who == "all" or (who == "book") == (x["src"] == m["book"]):
                    return "AW: same side after a profit"
        return None
    return rule


base_by, base_ref = BK.run(SPEC, ALPHA); bsc = K.evaluate(base_by)
def two(rule):
    by, ref = {}, []
    for d in NEW:
        by[d], r = BK.account_day(d, SPEC, rule); ref += [x for x in r if x["rule"].startswith("AW")]
    s, rows, _ = K._walk(by, NEW); pd = {}
    for d in NEW:
        rr = [r for r in rows if r["day"] == d]; pd[d] = [len(rr), sum(r["ret_pct"] <= 0 for r in rr), rr[-1]["money_after"] if rr else None]
    return {"end_rs": s["end_rs"], "trades": s["trades"], "lost": s["lost"], "per_day": pd, "ledger": rows, "refused": ref}


OUT = {"two": {"alpha": two(ALPHA)}}; o0, _ = BK.summary(base_by, [r for r in base_ref if "filler outside" not in r["rule"]], base_by); o0["x"] = 1.0; o0["aw"] = [0, 0, 0]; OUT["alpha"] = o0
BK.save(os.path.join(HERE, "awcards"), "alpha", base_by, "conductor_alpha", [r for r in base_ref if "filler outside" not in r["rule"]])
for who in ("all", "book", "others"):
    for mins in (5, 10, 15, 20, 30):
        for least in (0.0, 3.0):
            if least and who != "all": continue
            nm = "%s_%d%s" % (who, mins, "_3pct" if least else ""); rule = BK.both(ALPHA, after_win(mins, who, least))
            by, ref = BK.run(SPEC, rule); ref = [r for r in ref if "filler outside" not in r["rule"]]; aw = [r for r in ref if r["rule"].startswith("AW")]
            o, sc = BK.summary(by, ref, base_by); o["x"] = round(o["all36"]["end_rs"] / bsc["all36"]["end_rs"], 3); o["worst_day_pct"] = sc["all36"]["worst_day_pct"]
            o["aw"] = [sum(r["ret_pct"] <= 0 for r in aw), sum(0 < r["ret_pct"] < 20 for r in aw), sum(r["ret_pct"] >= 20 for r in aw)]; o["aw_list"] = aw
            o["big"] = sum(r["ret_pct"] >= 20 for r in sc["ledger"]); OUT[nm] = o; OUT["two"][nm] = two(rule)
            if who == "all" and not least: BK.save(os.path.join(HERE, "awcards"), nm, by, nm, ref)
            a = o["all36"]; t2 = OUT["two"][nm]
            print(f"{nm:16s} L{a['lost']:3d}/{a['trades']:3d} x{o['x']:.3f} {a['end_rs']/1e7:9.0f}cr live {o['live10']['end_rs']:>9,d} f18x {o['first18']['end_rs']/o0['first18']['end_rs']:.2f} l18x {o['last18']['end_rs']/o0['last18']['end_rs']:.2f} costs {o['real_costs']['end_rs']/1e7:.2f} fall {a['deepest_fall_pct']:.0f} AW refused {o['aw']} days {o['days']} big {o['big']} | 14-15 Dec {t2['lost']}/{t2['trades']} {t2['end_rs']:,}", flush=True)
o0["big"] = sum(r["ret_pct"] >= 20 for r in bsc["ledger"]); o0["worst_day_pct"] = bsc["all36"]["worst_day_pct"]
print("alpha", o0["all36"], "big", o0["big"], "| 14-15 Dec", OUT["two"]["alpha"]["end_rs"])
json.dump(OUT, open(os.path.join(HERE, "afterwin.json"), "w"), indent=1, default=str)
