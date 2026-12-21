import json, sys
rows = json.load(open(sys.argv[1])); grp = sys.argv[2] if len(sys.argv) > 2 else None; top = int(sys.argv[3]) if len(sys.argv) > 3 else 0
S = [r for r in rows if grp in (None, "all") or r.get("group") == grp]
if top: S = sorted(S, key=lambda r: -r["all36"])[:top]
c = lambda x: f"{x/1e7:7.2f}"
print("name                              lost/trd   all36    live   f18    l18   nobig   cost  fall   +/-   refL refW bigW  (crore)")
for o in S:
    print(f"{o['name'][:32]:32s} {o['lost']:4d}/{o['trades']:3d} {c(o['all36'])} {o['live10']/1e5:6.2f}L {c(o['first18'])} {c(o['last18'])} {c(o['no_big_days'])} {c(o['real_costs'])} {o['fall']:6.1f} {o['better']:2d}/{o['worse']:2d} {o['ref_losers']:4d} {o['ref_winners']:4d} {o['ref_biggest_winner_pct']:5.1f}")
