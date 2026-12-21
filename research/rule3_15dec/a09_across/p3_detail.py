"""a09 part 2b: the few fillers that looked alive in the scan, with neighbours, placebos and the two shadow leaders."""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8989"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import p2_fill as P
K = P.K; t0 = time.time()
cr = lambda v: f"{v/1e7:8.2f}cr" if abs(v) >= 1e7 else f"{v/1e5:7.2f}L "
books = sys.argv[1].split(","); policy = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
path = f"p3_detail_{policy or 'live'}.json"; OUT = json.load(open(path)) if os.path.exists(path) else {}
def show(nm, by, b=None, filler=None):
    o = P.brief(by, filler); a = o["all36"]
    s = f"{nm:38s} L{a['lost']:3d}/{a['trades']:3d} {cr(a['end_rs'])} live {cr(o['live10']['end_rs'])} f18 {cr(o['first18']['end_rs'])} l18 {cr(o['last18']['end_rs'])} nobig {cr(o['no_big_days']['end_rs'])} costs {cr(o['real_costs']['end_rs'])} fall {a['deepest_fall_pct']:6.1f}"
    if filler:
        f = o["fill_all36"]; s += f" | filler {f['lost']}L/{f['trades']} bigW {f['big_wins_20pct']} bigL {f['big_losses_20pct']} (f18 {o['fill_first18']['lost']}L/{o['fill_first18']['trades']}, l18 {o['fill_last18']['lost']}L/{o['fill_last18']['trades']}, live {o['fill_live10']['lost']}L/{o['fill_live10']['trades']})"
    print(s, flush=True); return o
base = {}
for mnt in (30, 60, 90, 120):
    by, _ = P.fill_run(None, minutes=mnt, policy=policy); base[mnt] = show(f"no filler, side {mnt}", by)
OUT["_base"] = {str(k): v for k, v in base.items()}
for b in books:
    print("==", b, P.fam(b)); R_ = OUT.setdefault(b, {})
    for tier in (1, 2):
        for fs in ("same", "any", "other"):
            for mnt in (30, 60, 90, 120):
                k = f"t{tier}_{fs}_{mnt}"; by, _ = P.fill_run(b, minutes=mnt, tier=tier, fside=fs, policy=policy); R_[k] = show("  " + k, by, None, b)
        for wh in ("always", "notrest"):
            k = f"t{tier}_{wh}_60"; by, _ = P.fill_run(b, minutes=60, tier=tier, when=wh, policy=policy); R_[k] = show("  placebo " + k, by, None, b)
    json.dump(OUT, open(path, "w"), indent=1)
    if time.time() - t0 > 95: print("STOP EARLY"); break
print("done", round(time.time() - t0), "s")
