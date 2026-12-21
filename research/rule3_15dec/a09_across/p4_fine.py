"""a09: finer neighbours. (a) rule 3 alone at 40..80 min on the conductor, c9s, cxe; (b) filler window varied with the rule held at 60; (c) the filler's trades."""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8989"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import p2_fill as P
K = P.K; t0 = time.time(); OUT = {"rule_alone": {}, "filler_window": {}, "filler_trades": {}}
cr = lambda v: f"{v/1e7:8.2f}cr" if abs(v) >= 1e7 else f"{v/1e5:7.2f}L "
def show(nm, by, filler=None):
    o = P.brief(by, filler); a = o["all36"]
    s = f"{nm:34s} L{a['lost']:3d}/{a['trades']:3d} {cr(a['end_rs'])} live {cr(o['live10']['end_rs'])} f18 {cr(o['first18']['end_rs'])} l18 {cr(o['last18']['end_rs'])} nobig {cr(o['no_big_days']['end_rs'])} costs {cr(o['real_costs']['end_rs'])} fall {a['deepest_fall_pct']:6.1f}"
    if filler:
        f = o["fill_all36"]; s += f" | filler {f['lost']}L/{f['trades']} bigW {f['big_wins_20pct']} bigL {f['big_losses_20pct']} (f18 {o['fill_first18']['lost']}L/{o['fill_first18']['trades']}, l18 {o['fill_last18']['lost']}L/{o['fill_last18']['trades']})"
    print(s, flush=True); return o
for pol in (None, "c9s", "cxe"):
    print("rule 3 alone, side that lost,", pol or "conductor")
    for mnt in (40, 45, 50, 55, 60, 65, 70, 75, 80):
        by, _ = P.fill_run(None, minutes=mnt, policy=pol); OUT["rule_alone"][f"{pol or 'conductor'}_{mnt}"] = show(f"  {mnt} min", by)
for b, tier, fs in (("spot_pb45", 1, "same"), ("thr_hw", 1, "same"), ("thr_hw", 1, "any")):
    print("rule at 60; filler window varied:", b, tier, fs)
    for fm in (15, 30, 45, 50, 55, 60, 65, 70, 75, 90, 120):
        by, _ = P.fill_run(b, minutes=60, tier=tier, fside=fs, fill_minutes=fm); OUT["filler_window"][f"{b}_t{tier}_{fs}_{fm}"] = show(f"  window {fm}", by, b)
for b, tier, fs in (("spot_pb45", 1, "same"), ("thr_hw", 1, "same")):
    by, _ = P.fill_run(b, minutes=60, tier=tier, fside=fs); rows = []
    for d in K.DAYS:
        for t in by[d]:
            if t["src"] == b:
                rows.append({"day": d, "in": time.strftime("%H:%M", time.gmtime(float(t["t_in"]) + 19800)), "out": time.strftime("%H:%M", time.gmtime(float(t["t_out"]) + 19800)), "side": t["rr"], "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1)})
    OUT["filler_trades"][b] = rows; print(b, "trades:", " | ".join(f"{r['day'][5:]} {r['in']}-{r['out']} {r['side']} {r['ret_pct']:+.1f}" for r in rows))
json.dump(OUT, open("p4_fine.json", "w"), indent=1); print("done", round(time.time() - t0), "s")
