"""Screen 2 (no account run): more named conditions. Counts only."""
from lib import *
ALL = AK.BK.C.load()
EV = {"lead_far": [], "orb_pe": [], "brk_dte1": [], "lead_against": [], "edge_far_am": [], "lead_exp_14": [], "edge_pe": []}
for d in AK.K.DAYS:
    B = ALL[d]["books"]
    for t in B.get("ts_c20_9y", []):
        if dte(d) >= 5: EV["lead_far"].append((d, float(t["t_in"]), t["rr"]))
        if with_day(d, t) < -50: EV["lead_against"].append((d, float(t["t_in"]), t["rr"]))
    for t in B.get("spot_orb45", []):
        if t["rr"] == "PE": EV["orb_pe"].append((d, float(t["t_in"]), t["rr"]))
    for t in B.get("noise_brk", []):
        if dte(d) == 1: EV["brk_dte1"].append((d, float(t["t_in"]), t["rr"]))
    for t in B.get("apex_edge", []):
        if dte(d) >= 4 and hr(t) < 10: EV["edge_far_am"].append((d, float(t["t_in"]), t["rr"]))
        if t["rr"] == "PE": EV["edge_pe"].append((d, float(t["t_in"]), t["rr"]))
print({k: len(v) for k, v in EV.items()})
MINE = {"ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"}; rows = []
for en, evs in EV.items():
    for N in (5, 15, 30):
        for mode in ("same", "opp"):
            for Z in AK.K.BOOKS:
                if Z in MINE: continue
                n = l = 0; s = 0.0; seen = set()
                for d, t0, side in evs:
                    for t in ALL[d]["books"].get(Z, []):
                        ti = float(t["t_in"])
                        if t0 < ti <= t0 + 60 * N and ((t["rr"] == side) == (mode == "same")):
                            if (d, ti) in seen: break
                            seen.add((d, ti)); r = 100 * (float(t["exit"]) / float(t["entry"]) - 1); n += 1; l += r <= 0; s += r; break
                rows.append((en, N, mode, Z, n, l, round(s, 1)))
json.dump(rows, open(os.path.join(HERE, "screen2.json"), "w")); print("cells", len(rows))
for en in EV:
    rr = sorted([r for r in rows if r[0] == en and r[4] >= 8], key=lambda r: -r[6])[:8]
    print("==", en)
    for r in rr: print("  ", r[1], r[2], f"{r[3]:22s} n {r[4]:3d} lost {r[5]:3d} sum {r[6]:7.1f}")
