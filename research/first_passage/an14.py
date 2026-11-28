"""29 Nov: the version-3 production card (apex/engine/reach.py) against the stored twin trades and the real fills.
The harness gives the card what the live engine would give it:
  * v_min30 on the SPOT scale (history is futures: variance / 1.25; a recorded day without a spot panel uses the
    parity forward: / 1.39), because the card itself scales spot speed up to the futures;
  * theta in the unit the option in front of it really decays at: the model option of the history decays at the
    calendar rate, 375/1440 of theta_min, on ordinary days; real quotes are passed as they are."""
import datetime, json, math, pickle, sys, numpy as np
import fplab as L
from apex.engine import reach as R
from apex import config
FL = L.FL
CAL = 375.0 / 1440.0
def reg(t): return "R" if t["kind"] == "real" else ("H1" if t["day"] < "2025-11-01" else ("H2" if t["day"] < "2026-10-17" else None))
_SPOT = {}
def has_spot(day):
    if day not in _SPOT:
        D = FL.load_day(day); _SPOT[day] = bool(D is not None and np.isfinite(D["sis"][:, 2].astype(float)).mean() >= 0.8)
    return _SPOT[day]
def v_spot(t): return t["v"] / 1.25 if t["kind"] == "hist" else (t["v"] if has_spot(t["day"]) else t["v"] / 1.39)
class Bk:
    def __init__(s, name, ctl): s.name, s.p, s.ctl, s.pos = name, config.VARIANTS[name], ctl, None
def clock(t): return datetime.datetime.fromisoformat(t["day"]) + datetime.timedelta(hours=9, minutes=15, seconds=int(t["i"]))
def opt(t, dte0):
    th = t["theta"] * (CAL if (t["kind"] == "hist" and not dte0) else 1.0)
    return {"delta": t["delta"], "gamma": t["gamma"], "theta_min": th, "expiry": t["day"] if dte0 else "2099-01-01"}
def card_pb(t): return R.reach({"edge": {"v_min30": v_spot(t)}, "now_dt": clock(t)}, opt(t, False), t["entry"], Bk("apex_edge", {"pb_trade": {"rng": 60.0}, "ep_type": "SPOT-PULLBACK"}))
def card_orb(t): return R.reach({"edge": {"v_min30": v_spot(t)}, "now_dt": clock(t), "spot": 1000.0}, opt(t, t["dte0"]), t["entry"], Bk("spot_orb45", {"orb_trade": {"d": 1, "stop": 1000.0 - t["edge_pts"]}, "ep_type": "ORB"}))
def boot(rows, f, n=300, seed=1):
    days = sorted({t["day"] for _, t in rows}); by = {d: [r for r in rows if r[1]["day"] == d] for d in days}; rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        s = [r for d in rng.choice(days, len(days)) for r in by[d]]; out.append(f(s))
    return np.percentile(out, [2.5, 97.5])
def pair(rs, k, w):
    return (np.mean([c["p"]["20"] if k == "p20" else c[k] for c, _ in rs]), 100 * np.mean([t["why"] == w for _, t in rs]))
def main():
    B = [t for t in pickle.load(open("out/trades_B0.pkl", "rb")) if reg(t)]
    O = [t for t in pickle.load(open("out/orb_twin.pkl", "rb")) if reg(t)]
    print("== constants from the movement of Nifty after the entry (not from hit rates) ==")
    for nm, T_, ms, mb in (("pullback", B, (10, 15, 20, 30), (2, 5)), ("opening-range", O, (15, 30, 60, 120), (2, 5))):
        for s_ in ("H1", "H2", "H1+H2"):
            x = [t for t in T_ if reg(t) in s_.split("+")]; sg = np.array([t["sig"] for t in x])
            C = np.mean([np.nanstd(np.array([t[f"fav{m}"] for t in x]) / (sg * math.sqrt(m))) for m in ms]); S = np.mean([np.nanmean(np.array([t[f"fav{m}"] for t in x]) / sg) for m in mb])
            print("  %-14s %-6s n %4d  speed after / before %.3f   early bounce %.3f sigma" % (nm, s_, len(x), C, S))
    print("  in the card: pullback %.2f and %.2f, opening-range %.2f and 0" % (R.PB_SPEED_AFTER, R.PB_BOUNCE, R.ORB_SPEED_AFTER))
    print("\n== pullback book (+20 / -10 / 30 min): predicted -> happened, chances in 100 ==")
    for s_ in ("H1", "H2", "R"):
        rows = [(card_pb(t), t) for t in B if reg(t) == s_]
        print("  %s: %d entries carry a guide card (deep strike) and are left out" % (s_, sum(c["status"] != R.MATCHED for c, _ in rows)))
        rows = [r for r in rows if r[0]["status"] == R.MATCHED]
        a, b_, c_ = pair(rows, "p20", "TARGET"), pair(rows, "p_stop_first", "STOP"), pair(rows, "p_clock", "TIME")
        lo, hi = boot(rows, lambda rs: pair(rs, "p_stop_first", "STOP")[1] - pair(rs, "p_stop_first", "STOP")[0]); lo2, hi2 = boot(rows, lambda rs: pair(rs, "p20", "TARGET")[1] - pair(rs, "p20", "TARGET")[0])
        print("  %s n %d: +20 %% %.1f -> %.1f (gap 95 %% range %+.0f to %+.0f)   stop %.1f -> %.1f (%+.0f to %+.0f)   clock %.1f -> %.1f" % (s_, len(rows), *a, lo2, hi2, *b_, lo, hi, *c_))
        cl = [c["cls"] for c, _ in rows]
        print("     classes: " + "  ".join("%s n %d: +20 %% %.0f -> %.0f, mean result %+.2f %%, losers %.0f" % (k, cl.count(k), np.mean([c["p"]["20"] for c, _ in rows if c["cls"] == k]), 100 * np.mean([t["why"] == "TARGET" for c, t in rows if c["cls"] == k]), np.mean([t["ret"] for c, t in rows if c["cls"] == k]), 100 * np.mean([t["ret"] < 0 for c, t in rows if c["cls"] == k])) for k in ("LOW ODDS", "MIDDLE ODDS", "HIGH ODDS") if cl.count(k)))
        for nm, sel in (("before 10:45", lambda t: t["mins"] < 645), ("10:45-12:45", lambda t: 645 <= t["mins"] < 765), ("after 12:45", lambda t: t["mins"] >= 765)):
            rs = [r for r in rows if sel(r[1])]
            if rs: print("     %-12s n %3d: +20 %% %.0f -> %.0f   stop %.0f -> %.0f" % (nm, len(rs), *pair(rs, "p20", "TARGET"), *pair(rs, "p_stop_first", "STOP")))
    P10 = [t for t in pickle.load(open("out/trades_P10.pkl", "rb")) if reg(t)]
    for s_ in ("H1", "H2", "R"):
        rows = [(card_pb(t), t) for t in P10 if reg(t) == s_]
        print("  touches +10 %% (a +10 %% target run) %s n %d: %.1f -> %.1f" % (s_, len(rows), np.mean([c["p"]["10"] for c, _ in rows]), 100 * np.mean([t["why"] == "TARGET" for _, t in rows])))
    print("\n== opening-range book: premium SHOWS +X % before the stop, by 15:00 ==")
    for s_ in ("H1", "H2", "R"):
        for nm, sel in (("ordinary days", lambda t: not t["dte0"]), ("expiry days (guide)", lambda t: t["dte0"])):
            rows = [(card_orb(t), t) for t in O if reg(t) == s_ and sel(t)]
            if not rows: continue
            st = sorted({c["status"].split("_")[-1] for c, _ in rows})
            lo, hi = boot(rows, lambda rs: 100 * np.mean([t["peak"] >= 20 for _, t in rs]) - np.mean([c["p"]["20"] for c, _ in rs]))
            print("  %s %-20s n %3d %s: " % (s_, nm, len(rows), st) + "  ".join("+%d %% %.1f -> %.1f" % (X, np.mean([c["p"][str(X)] for c, _ in rows]), 100 * np.mean([t["peak"] >= X for _, t in rows])) for X in (10, 20, 30))
                  + "  (+20 gap %+.0f to %+.0f)  stop before +20: %.1f -> %.1f" % (lo, hi, np.mean([c["p_stop_first"] for c, _ in rows]), 100 * np.mean([t["stopped"] and t["peak"] < 20 for _, t in rows])))
            if nm == "ordinary days":
                cl = [c["cls"] for c, _ in rows]
                print("       classes: " + "  ".join("%s n %d: %.0f -> %.0f" % (k, cl.count(k), np.mean([c["p"]["20"] for c, _ in rows if c["cls"] == k]), 100 * np.mean([t["peak"] >= 20 for c, t in rows if c["cls"] == k])) for k in ("LOW ODDS", "MIDDLE ODDS") if cl.count(k)))
    print("\n== the REAL trades of both books (to 27 Nov), card as the live engine would have built it ==")
    A = json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json")); E = []; Q = []
    for t in A["source_trades"]:
        if not t.get("iv_in"): continue
        D = FL.load_day(t["day"])
        if D is None: continue
        i = int(round(t["tin"] - D["t_open"])); io = int(round(t["tout"] - D["t_open"])); call = t["side"] == "CE"; K = float(t["key"].split("|")[3]); d = 1 if call else -1
        fw = FL._ffill0(np.asarray(D["fwd"], float)); sp = D["sis"][:, 2].astype(float); spot_ok = np.isfinite(sp).mean() >= 0.8
        ser = FL._ffill0(sp) if spot_ok else fw
        v = L.var_min(ser, i)
        if not v or not np.isfinite(fw[i]): continue
        v = v if spot_ok else v / 1.39
        dl, gm, th = (float(x) for x in FL.greeks(fw[i], K, D["T"][i], float(t["iv_in"]) / 100, call))
        o = {"delta": dl, "gamma": gm, "theta_min": th, "expiry": t["key"].split("|")[2]}
        now = datetime.datetime.fromisoformat(t["day"]) + datetime.timedelta(hours=9, minutes=15, seconds=i)
        k = int(np.argmin(np.abs(D["K"] - K))); bid = D["opt"][:, k, 0 if call else 1, 0].astype(float)
        if t["book"] == "apex_edge":
            pbk = "pulled back" in (t.get("why") or "")
            c = R.reach({"edge": {"v_min30": v}, "now_dt": now}, o, t["entry"], Bk("apex_edge", {"pb_trade": {"rng": 60.0}, "ep_type": "SPOT-PULLBACK"} if pbk else {"ep_type": "SPOT-RETEST"}))
            if c["status"] != "unavailable": E.append((c, t["reason"].split(" ")[0]))
        else:
            hi_, lo_ = np.nanmax(ser[:2701]), np.nanmin(ser[:2701]); edge = lo_ if d > 0 else hi_
            c = R.reach({"edge": {"v_min30": v}, "now_dt": now, "spot": float(ser[i])}, o, t["entry"], Bk("spot_orb45", {"orb_trade": {"d": d, "stop": float(edge)}, "ep_type": "ORB"}))
            if c["status"] == "unavailable" or c.get("kind") != "orb": continue
            r = 100 * (bid[i + 1: L.R_FLAT + 1] / t["entry"] - 1); s2 = ser[i + 1: L.R_FLAT + 1]
            with np.errstate(invalid="ignore"): st = (r <= -20) | ((s2 - edge) * d <= 0)
            ks = int(np.argmax(st)) if st.any() else len(r); pk = np.nanmax(r[:ks + 1]); rr = 100 * (bid[i + 1: io + 1] / t["entry"] - 1)
            Q.append((c, pk, np.nanmax(rr) if np.isfinite(rr).any() else np.nan))
    for nm, sel in (("matched (ordinary-day pullbacks)", [x for x in E if x[0]["status"] == R.MATCHED]), ("guide (expiry day / deep strike / other)", [x for x in E if x[0]["status"] != R.MATCHED])):
        if sel: print("  pullback book, %s n %d: +20 %% %.1f -> %.1f (%d trades)   stop %.1f -> %.1f (%d trades)   luck about +- %.0f" % (nm, len(sel), np.mean([c["p"]["20"] for c, _ in sel]), 100 * np.mean([w == "TARGET" for _, w in sel]), sum(w == "TARGET" for _, w in sel), np.mean([c["p_stop_first"] for c, _ in sel]), 100 * np.mean([w == "STOP" for _, w in sel]), sum(w == "STOP" for _, w in sel), 100 * math.sqrt(0.25 / len(sel))))
    for nm, sel in (("matched", [x for x in Q if x[0]["status"] == R.MATCHED_SHOWN]), ("guide", [x for x in Q if x[0]["status"] != R.MATCHED_SHOWN])):
        if sel: print("  opening-range book, %s n %d: +20 %% shown before the stop if followed to the end %.1f -> %.1f (%d trades); shown while the book held it %.1f (%d trades)" % (nm, len(sel), np.mean([c["p"]["20"] for c, _, _ in sel]), 100 * np.mean([pk >= 20 for _, pk, _ in sel]), sum(pk >= 20 for _, pk, _ in sel), 100 * np.mean([h >= 20 for _, _, h in sel]), sum(h >= 20 for _, _, h in sel)))
if __name__ == "__main__":
    main()
