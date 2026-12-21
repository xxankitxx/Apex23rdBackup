"""Plain count on today's four with no rule: every account trade that follows a loss of its own family the same day,
sorted by how many minutes after that loss it was triggered. Not path dependent."""
import json, os, lib as B
R = B.R
by, _ = R.run(None)
rows = []
for d in R.K.DAYS:
    ts = by[d]
    for i, t in enumerate(ts):
        f = B.fam(t["src"]); trig = float(t.get("trigger_t") or t["t_in"])
        for ss in (True, False):
            x = B.last_loss(ts[:i], f, t["rr"] if ss else None)
            if x is None: continue
            rows.append({"day": d, "fam": f, "same_side": ss, "gap": (trig - float(x["t_out"])) / 60.0, "ret": 100 * (t["exit"] / t["entry"] - 1),
                         "exp": d in R.EXPIRY, "move": B.idx(d, trig) - B.idx(d, x["t_out"]), "side": t["rr"], "half": 1 if d in R.K.H1 else 2})
EDG = [0, 5, 15, 30, 45, 60, 75, 90, 120, 180, 240, 400]
def tab(sel, title):
    print(title)
    for a, b in zip(EDG, EDG[1:]):
        g = [r for r in sel if a <= r["gap"] < b]
        if not g: continue
        l = sum(r["ret"] <= 0 for r in g); big = max(r["ret"] for r in g)
        print(f"  {a:3d}-{b:3d} min: {len(g):3d} trades, lost {l:3d} ({100*l/len(g):3.0f}%), sum {sum(r['ret'] for r in g):7.1f}%, avg {sum(r['ret'] for r in g)/len(g):6.1f}%, biggest win {big:6.1f}%, wins>=30%: {sum(r['ret']>=30 for r in g)}")
for ss in (True, False):
    S = [r for r in rows if r["same_side"] == ss]
    tab(S, f"== {'side that lost' if ss else 'either side'}: all")
    for f in B.FAMS: tab([r for r in S if r["fam"] == f], f"-- {f}")
    tab([r for r in S if r["exp"]], "-- expiry days"); tab([r for r in S if not r["exp"]], "-- other days")
    tab([r for r in S if r["half"] == 1], "-- first 18"); tab([r for r in S if r["half"] == 2], "-- last 18")
al = [t for d in by for t in by[d]]
print("all trades avg ret", sum(100*(t['exit']/t['entry']-1) for t in al)/len(al), "lost share", sum(t['exit']<=t['entry'] for t in al)/len(al))
json.dump(rows, open(os.path.join(B.HERE, "s2_gaps.json"), "w"), indent=1)
