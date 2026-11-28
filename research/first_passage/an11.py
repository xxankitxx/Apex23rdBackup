"""the PRODUCTION card (apex/engine/reach.py, version 2) on the twin trades and on the real fills: predicted vs happened."""
import datetime, json, math, pickle, numpy as np
import fplab as L
from apex.engine import reach as R
from apex import config
FL = L.FL
def reg(t): return "R" if t["kind"] == "real" else ("H1" if t["day"] < "2025-11-01" else ("H2" if t["day"] < "2026-10-17" else None))
class Bk:
    def __init__(s, name, ctl): s.name, s.p, s.ctl, s.pos = name, config.VARIANTS[name], ctl, None
def card_pb(e, bid, dl, gm, th, v): return R.reach({"edge": {"v_min30": v}}, {"bid": bid, "delta": dl, "gamma": gm, "theta_min": th}, e, Bk("apex_edge", {"pb_trade": {"rng": 60.0}}))
def card_orb(e, bid, dl, gm, th, v, i, edge_pts):
    dt = datetime.datetime(2026, 1, 1, 9, 15) + datetime.timedelta(seconds=int(i))
    return R.reach({"edge": {"v_min30": v}, "now_dt": dt, "spot": 1000.0}, {"bid": bid, "delta": dl, "gamma": gm, "theta_min": th}, e, Bk("spot_orb45", {"orb_trade": {"d": 1, "stop": 1000.0 - edge_pts}}))
print("pullback book, production card:")
B = [t for t in pickle.load(open("out/trades_B0.pkl", "rb")) if reg(t)]
for s_ in ("H1", "H2", "R"):
    rows = [(card_pb(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["v"]), t) for t in B if reg(t) == s_]
    assert all(c["status"] == R.VERIFIED for c, _ in rows)
    print("  %s n %d: +20 %% %.1f -> %.1f   stop %.1f -> %.1f   clock %.1f -> %.1f" % (s_, len(rows), np.mean([c["p"]["20"] for c, _ in rows]), 100 * np.mean([t["why"] == "TARGET" for _, t in rows]),
          np.mean([c["p_stop_first"] for c, _ in rows]), 100 * np.mean([t["why"] == "STOP" for _, t in rows]), np.mean([c["p_clock"] for c, _ in rows]), 100 * np.mean([t["why"] == "TIME" for _, t in rows])))
    if s_ == "H2":
        for key, what in (("p20", "TARGET"), ("ps", "STOP")):
            pr = np.array([c["p"]["20"] if key == "p20" else c["p_stop_first"] for c, _ in rows]); y = np.array([t["why"] == what for _, t in rows], float); o = np.argsort(pr)
            print("     H2 %s in fifths: " % what + "  ".join("%.0f->%.0f" % (pr[ix].mean(), 100 * y[ix].mean()) for ix in np.array_split(o, 5)))
        cl = [c["cls"] for c, _ in rows]; print("     H2 classes:", {k: (cl.count(k), round(100 * np.mean([t["why"] == "TARGET" for (c, t) in rows if c["cls"] == k]), 1)) for k in set(cl)})
print("opening-range book, production card:")
O = [t for t in pickle.load(open("out/orb_twin.pkl", "rb")) if reg(t)]
for s_ in ("H1", "H2", "R"):
    rows = [(card_orb(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["v"], t["i"], t["edge_pts"]), t) for t in O if reg(t) == s_]
    assert all(c["status"] == R.VERIFIED_SHOWN for c, _ in rows)
    print("  %s n %d: " % (s_, len(rows)) + "  ".join("+%d %% %.1f -> %.1f" % (X, np.mean([c["p"][str(X)] for c, _ in rows]), 100 * np.mean([t["peak"] >= X for _, t in rows])) for X in (10, 20, 30))
          + "   stop before +20: %.1f -> %.1f" % (np.mean([c["p_stop_first"] for c, _ in rows]), 100 * np.mean([t["stopped"] and t["peak"] < 20 for _, t in rows])))
    if s_ == "H2":
        cl = [c["cls"] for c, _ in rows]; print("     H2 classes:", {k: (cl.count(k), round(100 * np.mean([t["peak"] >= 20 for (c, t) in rows if c["cls"] == k]), 1)) for k in set(cl)})
print("real fills, production card:")
A = json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json")); E = []
for t in A["source_trades"]:
    if t["book"] != "apex_edge" or not t.get("iv_in"): continue
    D = FL.load_day(t["day"])
    if D is None: continue
    i = int(round(t["tin"] - D["t_open"])); fw = FL._ffill0(np.asarray(D["fwd"], float)); call = t["side"] == "CE"; K = float(t["key"].split("|")[3])
    dl, gm, th = (float(x) for x in FL.greeks(fw[i], K, D["T"][i], float(t["iv_in"]) / 100, call)); v = L.var_min(fw, i)
    k = int(np.argmin(np.abs(D["K"] - K))); bid = float(D["opt"][i, k, 0 if call else 1, 0])
    c = card_pb(t["entry"], bid if np.isfinite(bid) else None, dl, gm, th, v)
    E.append((c, t["reason"].split(" ")[0], t["day"]))
print("  pullback book n %d: +20 %% %.1f -> %.1f   stop %.1f -> %.1f" % (len(E), np.mean([c["p"]["20"] for c, _, _ in E]), 100 * np.mean([w == "TARGET" for _, w, _ in E]), np.mean([c["p_stop_first"] for c, _, _ in E]), 100 * np.mean([w == "STOP" for _, w, _ in E])))
for c, w, d in E:
    if d == "2026-11-27": print("   27 Nov:", c["p"], "stop", c["p_stop_first"], "->", w)
