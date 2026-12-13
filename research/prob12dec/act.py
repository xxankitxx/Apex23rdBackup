"""12 Dec: the one question the new chance invites: would SELLING when it reads low have helped? Unseen days only, with
the engine's own table (apex/engine/winchance.py) fitted walk-forward on the stored rows."""
import json, os, pickle, sys
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT)
from apex.engine import winchance as WC
H = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(WC.ROWS, encoding="utf-8"))["rows"]
days = sorted({t["day"] for t in rows}); out = {c: [0, 0, 0.0] for c in (15, 20, 25, 30)}; n = 0
for i, d in enumerate(days):
    if i < WC.WARM_DAYS: continue
    m = WC._fit_model([t for t in rows if t["day"] < d])
    for t in (t for t in rows if t["day"] == d):
        if not t["g30"]: continue
        n += 1
        ps = [(100 * WC._p(m, WC._x(t["fam"], g, (k + 1) * WC.STEP_S / 60.0)), g) for k, g in enumerate(t["g30"])]
        for c in out:
            hit = next((x for x in ps if x[0] <= c), None)
            if hit: out[c][0] += 1; out[c][1] += t["won"]; out[c][2] += hit[1] - t["ret"]
for c, v in out.items(): print(f"sell at the first reading <= {c} in 100: {v[0]} trades sold, {v[1]} of them would have won, net change {v[2]:+.1f} points of premium ({n} trades)")
pickle.dump({c / 100: (v[0], v[1], round(v[2], 1)) for c, v in out.items()}, open(os.path.join(H, "out", "act.pkl"), "wb"))
