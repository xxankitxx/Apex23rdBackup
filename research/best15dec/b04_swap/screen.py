"""Screen (no account run): which other books' paper signals arrive within N minutes of (T1) a Breakout paper entry before 13:00,
(T2) a refusal by alpha's rules, (T3) an Edge entry 11-13h, (T4) a Leader entry from 14:00. Counts only; results are hindsight and are
checked afterwards in the account."""
import pickle
from lib import *
REC = {}
def recorder(day, trig, m, t, closed, ctx):
    msg = AK.ALPHA(day, trig, m, t, closed, ctx)
    if msg and "filler outside" not in msg: REC.setdefault(day, []).append((float(trig), m["book"], t["rr"], str(msg)))
    return msg
by, ref = AK.run(base=recorder)
o = AK.score(by, ref); print(AK.line("check alpha", o))
ALL = AK.BK.C.load()
EV = {"brk_pre13": [], "ref_B": [], "ref_rest": [], "ref_allrest": [], "ref_OR": [], "edge_1113": [], "lead_14": [], "brk_any": [], "ref_any": []}
for d in AK.K.DAYS:
    for t in ALL[d]["books"].get("noise_brk", []):
        EV["brk_any"].append((d, float(t["t_in"]), t["rr"]))
        if hr(t) < 13: EV["brk_pre13"].append((d, float(t["t_in"]), t["rr"]))
    for t in ALL[d]["books"].get("apex_edge", []):
        if 11 <= hr(t) < 13: EV["edge_1113"].append((d, float(t["t_in"]), t["rr"]))
    for t in ALL[d]["books"].get("ts_c20_9y", []):
        if hr(t) >= 14: EV["lead_14"].append((d, float(t["t_in"]), t["rr"]))
    for trig, b, s, msg in REC.get(d, []):
        k = "ref_B" if msg == "B" else "ref_allrest" if "all rest" in msg else "ref_OR" if "Opening" in msg else "ref_rest"
        EV[k].append((d, trig, s)); EV["ref_any"].append((d, trig, s))
print({k: len(v) for k, v in EV.items()})
pickle.dump({"EV": EV, "REC": REC}, open(os.path.join(HERE, "events.pkl"), "wb"))
MINE = {"ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"}
rows = []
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
                            k = (d, ti)
                            if k in seen: break
                            seen.add(k); r = 100 * (float(t["exit"]) / float(t["entry"]) - 1); n += 1; l += r <= 0; s += r; break
                rows.append((en, N, mode, Z, n, l, round(s, 1)))
json.dump(rows, open(os.path.join(HERE, "screen.json"), "w"))
print("cells", len(rows))
for en in EV:
    rr = sorted([r for r in rows if r[0] == en and r[4] >= 8], key=lambda r: -r[6])[:12]
    print("==", en)
    for r in rr: print("  ", r[1], r[2], f"{r[3]:22s} n {r[4]:3d} lost {r[5]:3d} sum {r[6]:7.1f}")
