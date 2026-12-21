"""15 Dec: every named conductor plain and with filter B + rule G. Writes apply.json and cards/<name>.json."""
import json, os
import bkit as BK
K = BK.K; HERE = os.path.dirname(os.path.abspath(__file__)); out = {}
base_by, _ = BK.run(BK.CONDUCTORS["four"])
HOW = {"four": "Today's four: ts_c20_9y (Leader), Opening range, Pullback, Breakout", "c9s": "c20_9s in the Leader's place, the other three as today", "cxe": "Leader by kind of day: ts_c20_9y on expiry days, c20_9s on others",
       "clock": "Leader by the clock: fx_c20_9y before 11:00, c20_9s after", "p02pool": "c20_9s + Opening range + Pullback + p02_clock", "c9s_fade": "c20_9s + Opening range + Pullback + fade3x",
       "ts_fade": "ts_c20_9y + Opening range + Pullback + fade3x", "c9s_three": "c20_9s + Opening range + Pullback (no Breakout)", "ts_three": "ts_c20_9y + Opening range + Pullback (no Breakout)"}
for nm, spec in BK.CONDUCTORS.items():
    for tag, rule in (("", None), ("_BG", BK.bg())):
        by, ref = BK.run(spec, rule); o, sc = BK.summary(by, ref, base_by)
        BK.save(os.path.join(HERE, "cards"), nm + tag, by, HOW[nm] + (" + filter B + rule G" if tag else ""), ref)
        o["how"] = HOW[nm]; o["books"] = {}
        for r in sc["ledger"]:
            c = o["books"].setdefault(r["book"], [0, 0]); c[0] += 1; c[1] += r["ret_pct"] <= 0
        out[nm + tag] = o; a = o["all36"]
        print(f"{nm+tag:14s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:8.2f}cr live {o['live10']['end_rs']:>9,d} ({o['live10']['lost']}/{o['live10']['trades']}) f18 {o['first18']['end_rs']/1e5:6.1f}L l18 {o['last18']['end_rs']/1e7:5.2f}cr nobig {o['no_big_days']['end_rs']/1e7:5.2f}cr costs {o['real_costs']['end_rs']/1e7:4.2f}cr livecosts {o['real_costs_live10']['end_rs']:,} fall {a['deepest_fall_pct']:.0f} worst {a['worst_day_pct']:.0f} ref {o['refused']} days {o['days']} {o['books']}")
json.dump(out, open(os.path.join(HERE, "apply.json"), "w"), indent=1)
