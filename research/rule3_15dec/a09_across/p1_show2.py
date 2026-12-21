import json
A = json.load(open("p1_accounts.json")); B = json.load(open("p1_books.json"))
cr = lambda v: f"{v/1e7:8.2f}cr" if abs(v) >= 1e7 else f"{v/1e5:7.2f}L "
V = ["side_30", "side_60", "side_90", "side_120", "either_30", "either_60", "either_90", "either_120"]
# distinct accounts
seen = {}; 
for k, v in A.items():
    key = (v["base"]["all36"]["end_rs"], v["base"]["all36"]["trades"], v["rules"]["side_60"]["all36"]["end_rs"])
    seen.setdefault(key, []).append(k)
print("distinct accounts", len(seen)); [print("  same:", g) for g in seen.values() if len(g) > 1]
DA = {g[0]: A[g[0]] for g in seen.values()}
def tally(D, label):
    print(label, len(D)); out = {}
    for vn in V:
        rows = [v["rules"][vn]["vs"] for v in D.values()]; f = lambda key: sum(r[key] for r in rows)
        dd = sum(r["days_better"] > r["days_worse"] for r in rows); ld = sum(r["live_days_better"] > r["live_days_worse"] for r in rows)
        out[vn] = {"n": len(rows), "changed": sum(not r["same"] for r in rows), "fewer_losers": f("fewer_losers"), "more_money": f("more_money"), "more_money_costs": f("more_costs"), "more_live": f("more_live"), "more_live_costs": f("more_live_costs"),
                   "more_first18": f("more_first18"), "more_last18": f("more_last18"), "more_no_big": f("more_no_big"), "more_days_better_than_worse": dd, "more_live_days_better_than_worse": ld,
                   "all_four": sum(r["fewer_losers"] and r["more_money"] and r["more_costs"] and r["more_live"] for r in rows),
                   "refused_losers": sum(v["rules"][vn]["refused_losers"] for v in D.values()), "refused_winners": sum(v["rules"][vn]["refused_winners"] for v in D.values())}
        o = out[vn]
        print(f"  {vn:11s} fewer L {o['fewer_losers']:3d} | money {o['more_money']:3d} | costs {o['more_money_costs']:3d} | live {o['more_live']:3d} | live+costs {o['more_live_costs']:3d} | f18 {o['more_first18']:3d} l18 {o['more_last18']:3d} | nobig {o['more_no_big']:3d} | days+>- {dd:3d} | live days+>- {ld:3d} | all4 {o['all_four']:3d} | refused L{o['refused_losers']} W{o['refused_winners']}")
    return out
T = {"accounts33": tally(A, "ACCOUNTS all 33"), "accounts_distinct": tally(DA, "ACCOUNTS distinct"), "books120": tally(B, "BOOKS 120")}
B20 = {k: v for k, v in B.items() if v["base"]["all36"]["trades"] >= 36}
T["books_36plus_trades"] = tally(B20, "BOOKS with 36+ trades")
BW = {k: v for k, v in B.items() if v["base"]["all36"]["end_rs"] > 1e5}
T["books_profitable"] = tally(BW, "BOOKS that end above the start alone")
json.dump(T, open("p1_tally.json", "w"), indent=1)
print("\nbiggest gain, accounts (side_60), by money ratio")
for k, v in sorted(DA.items(), key=lambda kv: -kv[1]["rules"]["side_60"]["all36"]["end_rs"] / max(1, kv[1]["base"]["all36"]["end_rs"])):
    b, c = v["base"], v["rules"]["side_60"]
    print(f"  {k:20s} x{c['all36']['end_rs']/max(1,b['all36']['end_rs']):6.1f} costs x{c['real_costs']['end_rs']/max(1,b['real_costs']['end_rs']):5.2f} live x{c['live10']['end_rs']/b['live10']['end_rs']:5.2f} days +{c['vs']['days_better']} -{c['vs']['days_worse']} live +{c['vs']['live_days_better']} -{c['vs']['live_days_worse']}")
print("\nc9s / cxe / conductor all variants")
for k in ("conductor", "conductor_c9s", "conductor_cxe"):
    b = A[k]["base"]; print(f" {k} base L{b['all36']['lost']}/{b['all36']['trades']} {cr(b['all36']['end_rs'])} live {cr(b['live10']['end_rs'])} f18 {cr(b['first18']['end_rs'])} l18 {cr(b['last18']['end_rs'])} nobig {cr(b['no_big_days']['end_rs'])} costs {cr(b['real_costs']['end_rs'])} fall {b['all36']['deepest_fall_pct']}")
    for vn in V:
        c = A[k]["rules"][vn]
        print(f"   {vn:11s} L{c['all36']['lost']:3d}/{c['all36']['trades']:3d} {cr(c['all36']['end_rs'])} live {cr(c['live10']['end_rs'])} f18 {cr(c['first18']['end_rs'])} l18 {cr(c['last18']['end_rs'])} nobig {cr(c['no_big_days']['end_rs'])} costs {cr(c['real_costs']['end_rs'])} fall {c['all36']['deepest_fall_pct']:6.1f} d+{c['vs']['days_better']} -{c['vs']['days_worse']} live d+{c['vs']['live_days_better']} -{c['vs']['live_days_worse']} ref L{c['refused_losers']} W{c['refused_winners']}")
print("\nbooks by family, side_60: fewer losers / more money / costs / live")
fams = {}
for k, v in B.items():
    r = v["rules"]["side_60"]["vs"]; f = fams.setdefault(v["family"] if v["family"] in ("Leader", "t28", "Fade", "Control", "Pullback", "Forecast", "Opening range") else "other", [0, 0, 0, 0, 0])
    f[0] += 1; f[1] += r["fewer_losers"]; f[2] += r["more_money"]; f[3] += r["more_costs"]; f[4] += r["more_live"]
for k, f in fams.items(): print(f"  {k:14s} n {f[0]:3d} fewerL {f[1]:3d} money {f[2]:3d} costs {f[3]:3d} live {f[4]:3d}")
for bk in ("ts_c20_9y", "c20_9y", "c20_9s", "spot_orb45", "apex_edge", "noise_brk"):
    v = B[bk]; b = v["base"]; print(f" {bk} alone base L{b['all36']['lost']}/{b['all36']['trades']} {cr(b['all36']['end_rs'])} live {cr(b['live10']['end_rs'])} costs {cr(b['real_costs']['end_rs'])}")
    for vn in ("side_30", "side_60", "side_90", "side_120", "either_60"):
        c = v["rules"][vn]; print(f"     {vn:10s} L{c['all36']['lost']:3d}/{c['all36']['trades']:3d} {cr(c['all36']['end_rs'])} live {cr(c['live10']['end_rs'])} costs {cr(c['real_costs']['end_rs'])} l18 {cr(c['last18']['end_rs'])} ref L{c['refused_losers']} W{c['refused_winners']}")
