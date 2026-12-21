import json, sys
A = json.load(open("p1_accounts.json")); B = json.load(open("p1_books.json"))
cr = lambda v: f"{v/1e7:9.2f}cr" if abs(v) >= 1e7 else f"{v/1e5:8.2f}L "
V = ["side_30", "side_60", "side_90", "side_120", "either_30", "either_60", "either_90", "either_120"]
def tally(D, label):
    ok = {k: v for k, v in D.items() if "error" not in v}
    print(label, "n", len(ok), "errors", [k for k in D if k not in ok])
    live = {k: v for k, v in ok.items() if v["base"]["all36"]["trades"] > 0}
    print(" with trades:", len(live))
    for vn in V:
        rows = [v["rules"][vn]["vs"] for v in live.values()]
        ch = [r for r in rows if not r["same"]]
        f = lambda key: sum(r[key] for r in rows)
        print(f"  {vn:11s} changed {len(ch):3d} | fewer losers {f('fewer_losers'):3d} | lower loss share {f('lower_loss_share'):3d} | more money {f('more_money'):3d} | more w/ costs {f('more_costs'):3d} | more live {f('more_live'):3d} | live+costs {f('more_live_costs'):3d} | first18 {f('more_first18'):3d} last18 {f('more_last18'):3d} | no-big {f('more_no_big'):3d} | shallower fall {f('shallower_fall'):3d} | ALL4 {sum(r['fewer_losers'] and r['more_money'] and r['more_costs'] and r['more_live'] for r in rows):3d}")
tally(A, "ACCOUNTS"); tally(B, "BOOKS")
print()
for vn in ("side_60", "either_60"):
    print(vn)
    for k, v in A.items():
        if "error" in v: print(k, v["error"]); continue
        b, c = v["base"], v["rules"][vn]
        print(f" {k:20s} base L{b['all36']['lost']:3d}/{b['all36']['trades']:3d} {cr(b['all36']['end_rs'])} live {cr(b['live10']['end_rs'])} costs {cr(b['real_costs']['end_rs'])} fall {b['all36']['deepest_fall_pct']:6.1f} || rule L{c['all36']['lost']:3d}/{c['all36']['trades']:3d} {cr(c['all36']['end_rs'])} live {cr(c['live10']['end_rs'])} costs {cr(c['real_costs']['end_rs'])} nobig {cr(c['no_big_days']['end_rs'])}(b {cr(b['no_big_days']['end_rs'])}) fall {c['all36']['deepest_fall_pct']:6.1f} d+{c['vs']['days_better']} -{c['vs']['days_worse']} live d+{c['vs']['live_days_better']} -{c['vs']['live_days_worse']} ref L{c['refused_losers']} W{c['refused_winners']}")
