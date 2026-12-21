"""15 Dec 2026 (owner): trades held 10-15 minutes or more that end under +3 %. How many, and what a time check does to them.
Read-only research. Writes flat.json and flatcards/<name>.json.   py -3.13 research/best15dec/flat.py"""
import json, os, sys
import numpy as np
import bkit as BK, bverify as V
sys.argv = sys.argv[:1]
K, fam, loss = BK.K, BK.fam, BK.loss; L = BK.L; HERE = os.path.dirname(os.path.abspath(__file__)); FB = "spot_pb45"


def filler(mins=60, book=FB):
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != book: return None
        ok = any(loss(x) and fam(x["src"]) == "Leader" and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * mins for x in closed)
        return None if ok else "filler outside its window"
    return rule


F4 = BK.CONDUCTORS["four"]; F5 = {**F4, "extra": [FB]}
ACC = {"top": (F5, BK.both(filler(), V.G(), V.B(15.0), V.L45(), V.ORopen)), "fill": (F5, BK.both(filler(), V.BG)), "BG": (F4, V.BG), "four": (F4, None)}
_P = {}


def path(day, t):
    k = (day, t["strike"], t["rr"], round(float(t["t_in"])))
    if k not in _P: _P[k] = L.bidpath(day, t)
    return _P[k]


def timecheck(M, X, kind="now", books=None, M2=None):
    """at minute M the trade is sold at the bid when it is under +X % (kind 'now') or has never been +X % up (kind 'peak'). M2: a second look."""
    def xf(day, book, t):
        if books and fam(book) not in books and book not in books: return t
        b = path(day, t)
        if b is None: return t
        e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"])))
        for mm in ([M] if M2 is None else [M, M2]):
            s = int(mm * 60)
            if s >= n or s >= len(b) or not np.isfinite(b[s]): return t
            r = 100.0 * (float(b[s]) / e - 1.0); pk = 100.0 * (float(np.nanmax(b[1:s + 1])) / e - 1.0)
            if (r if kind == "now" else pk) < X:
                t2 = dict(t); to = float(t["t_in"]) + s; x = float(b[s])
                t2.update(exit=x, t_out=to, _out=to, ret_pct=round(r, 3), reason="TIMECHECK", _own_ret=100.0 * (float(t["exit"]) / e - 1.0), _own_hold=n / 60.0)
                if t2.get("pnl_rs") is not None and t.get("qty"): t2["pnl_rs"] = round((x - e) * float(t["qty"]), 2)
                return t2
        return t
    return xf


def hindsight(M, X, how):
    """NOT a usable rule: knows the future. 'sell': trades that will be held M+ minutes and end under +X % are sold at minute M."""
    def xf(day, book, t):
        e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"]))); own = 100.0 * (float(t["exit"]) / e - 1.0)
        if n < M * 60 or own >= X: return t
        return timecheck(M, 1e9)(day, book, t)
    return xf


base = {}
for a, (sp, ru) in ACC.items():
    by, ref = BK.run(sp, ru); ref = [r for r in ref if "filler outside" not in r["rule"]]; base[a] = (by, ref)


def one(acc, xf, save=None, how=""):
    sp, ru = ACC[acc]; by, ref = BK.run(sp, ru, xform=xf); ref = [r for r in ref if "filler outside" not in r["rule"]]
    o, sc = BK.summary(by, ref, base[acc][0]); o["worst_day_pct"] = sc["all36"]["worst_day_pct"]; o["x"] = round(o["all36"]["end_rs"] / K.evaluate(base[acc][0])["all36"]["end_rs"], 3)
    # what happened to the trades that were sold at the check
    cut = [0, 0, 0, 0, 0.0, 0.0]; lst = []
    if xf is not None:
        D = BK.C.load()
        for d in K.DAYS:
            for x in by[d]:
                src = x["src"]; t0 = next((t for t in D[d]["books"][src] if abs(float(t["t_in"]) - float(x["t_in"])) < 0.5), None)
                if t0 is None: continue
                t2 = xf(d, src, t0)
                if t2.get("reason") == "TIMECHECK" and t2 is not t0 and abs(float(x["t_out"]) - float(t2["t_out"])) < 1.0:
                    ow = t2["_own_ret"]; cut[0] += 1; cut[1] += ow < 3; cut[2] += 3 <= ow < 20; cut[3] += ow >= 20; cut[4] += t2["ret_pct"]; cut[5] += ow
                    lst.append({"day": d, "book": src, "side": x["rr"], "t_in": float(x["t_in"]), "sold_pct": round(t2["ret_pct"], 1), "own_pct": round(ow, 1), "own_hold_min": round(t2["_own_hold"])})
    o["cut"] = cut[:4] + [round(cut[4] / max(cut[0], 1), 2), round(cut[5] / max(cut[0], 1), 2)]
    led = sc["ledger"]; hold = lambda r: (r["t_out"] - r["t_in"]) / 60.0
    o["flat10"] = sum(hold(r) >= 10 and r["ret_pct"] < 3 for r in led); o["flat15"] = sum(hold(r) >= 15 and r["ret_pct"] < 3 for r in led); o["big"] = sum(r["ret_pct"] >= 20 for r in led)
    if save:
        sc2 = BK.save(os.path.join(HERE, "flatcards"), save, by, how, ref); sc2 = None
        json.dump(lst, open(os.path.join(HERE, "flatcards", save + "_cut.json"), "w"), indent=1)
    return o, sc


def main():
    global OUT
    OUT = {"base": {}}
    # 1. the flat long-held trades in each account as it stands
    for a in ACC:
        o, sc = one(a, None, save="base_" + a, how=a + ", exits as recorded"); led = sc["ledger"]; hold = lambda r: (r["t_out"] - r["t_in"]) / 60.0; tab = {}
        for mn in (10, 15):
            for lab, f in (("flat", lambda r: r["ret_pct"] < 3), ("small", lambda r: 3 <= r["ret_pct"] < 20), ("big", lambda r: r["ret_pct"] >= 20)):
                rr = [r for r in led if hold(r) >= mn and f(r)]
                tab["%d_%s" % (mn, lab)] = [len(rr), sum(r["ret_pct"] <= 0 for r in rr), round(float(np.mean([r["ret_pct"] for r in rr])), 2) if rr else 0.0, round(float(np.mean([hold(r) for r in rr])), 1) if rr else 0.0]
        rr = [r for r in led if hold(r) < 10]; tab["short"] = [len(rr), sum(r["ret_pct"] <= 0 for r in rr), round(float(np.mean([r["ret_pct"] for r in rr])), 2), sum(r["ret_pct"] >= 20 for r in rr)]
        byb = {}
        for r in led:
            if hold(r) >= 10:
                c = byb.setdefault(r["book"], [0, 0, 0]); c[0] += 1; c[1] += r["ret_pct"] < 3; c[2] += r["ret_pct"] >= 20
        o["tab"] = tab; o["by_book"] = byb; OUT["base"][a] = o
        if a == "top":
            # where each long-held trade stood at minute 5, 10, 15, 20
            D = BK.C.load(); rows = []
            for r in led:
                if hold(r) < 10: continue
                t0 = next(t for t in D[r["day"]]["books"][r["book"]] if abs(float(t["t_in"]) - r["t_in"]) < 0.5); b = path(r["day"], t0); e = float(t0["entry"]); at = {}
                for mm in (5, 10, 15, 20, 30):
                    s = mm * 60
                    at[str(mm)] = None if b is None or s >= len(b) or s > r["t_out"] - r["t_in"] or not np.isfinite(b[s]) else round(100.0 * (float(b[s]) / e - 1.0), 1)
                pk10 = None if b is None else round(100.0 * (float(np.nanmax(b[1:601])) / e - 1.0), 1)
                rows.append({"day": r["day"], "book": r["book"], "side": r["side"], "t_in": r["t_in"], "t_out": r["t_out"], "ret_pct": r["ret_pct"], "hold": round(hold(r)), "at": at, "peak10": pk10})
            OUT["long_trades"] = rows
    print("base", {a: (OUT["base"][a]["all36"]["lost"], OUT["base"][a]["all36"]["trades"], OUT["base"][a]["flat10"], OUT["base"][a]["flat15"], OUT["base"][a]["big"]) for a in ACC}, flush=True)

    # 2. the time check, every setting, on the highest performer
    G = {}
    for M in (5, 10, 15, 20, 30):
        for X in (-10, -5, -3, 0, 1, 2, 3, 5):
            G["now|%d|%d" % (M, X)] = one("top", timecheck(M, X))[0]
        for X in (1, 2, 3, 5):
            G["peak|%d|%d" % (M, X)] = one("top", timecheck(M, X, "peak"))[0]
        print("grid", M, flush=True)
    for X in (0, 3):
        G["now|10+15|%d" % X] = one("top", timecheck(10, X, M2=15))[0]; G["now|10+20|%d" % X] = one("top", timecheck(10, X, M2=20))[0]; G["now|15+30|%d" % X] = one("top", timecheck(15, X, M2=30))[0]
    OUT["grid"] = G
    # 3. per book (10 and 15 minutes, under +3 % and under 0 %)
    PB = {}
    for M in (10, 15):
        for X in (0, 3):
            for nm, bs in (("Leader", ("Leader",)), ("Opening range", ("spot_orb45",)), ("Pullback", ("apex_edge",)), ("Breakout", ("noise_brk",)), ("Filler", (FB,)), ("all but Leader", ("spot_orb45", "apex_edge", "noise_brk", FB))):
                PB["%s|%d|%d" % (nm, M, X)] = one("top", timecheck(M, X, books=bs))[0]
    OUT["per_book"] = PB; print("per book done", flush=True)
    # 4. hindsight ceiling (knows the future)
    OUT["hindsight"] = {"%d|%d" % (M, X): one("top", hindsight(M, X, "sell"), save="hind_%d_%d" % (M, X), how="HINDSIGHT: trades that will be held %d+ min and end under +%d %% are sold at minute %d" % (M, X, M))[0] for M in (10, 15) for X in (3,)}
    # 5. the main settings on every account, saved in full
    MAIN = {"tc10_3": (10, 3, "now"), "tc15_3": (15, 3, "now"), "tc10_0": (10, 0, "now"), "tc15_0": (15, 0, "now"), "tc20_0": (20, 0, "now"), "tc30_0": (30, 0, "now"), "tc15_m5": (15, -5, "now"), "tc30_m5": (30, -5, "now")}
    OUT["main"] = {}
    for nm, (M, X, kd) in MAIN.items():
        for a in ACC:
            OUT["main"][nm + "|" + a] = one(a, timecheck(M, X, kd), save=(nm + "_" + a) if a == "top" else None, how="%s: sold at minute %d when under %+d %%" % (a, M, X))[0]
        print("main", nm, OUT["main"][nm + "|top"]["all36"], OUT["main"][nm + "|top"]["cut"], flush=True)
    json.dump(OUT, open(os.path.join(HERE, "flat.json"), "w"), indent=1, default=str)
    bt = K.evaluate(base["top"][0])["all36"]["end_rs"]
    print("best grid by money:", sorted(((v["all36"]["end_rs"] / bt, k, v["all36"]["lost"], v["all36"]["trades"], v["cut"], v["flat10"]) for k, v in G.items()), reverse=True)[:8])
    print("hindsight", {k: (v["x"], v["all36"]["lost"], v["all36"]["trades"]) for k, v in OUT["hindsight"].items()})


if __name__ == "__main__":
    main()
