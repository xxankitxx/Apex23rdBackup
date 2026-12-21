"""17 Dec 2026: every reading of the owner's rule on the 40 taped days -> result.json.   py -3.13 research/rest17dec/rest_run.py
Read-only on data/. See rkit.py."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rkit as T
D = T.DAYS; H1, H2 = D[:20], D[20:]; NO17 = [d for d in D if d != "2026-12-17"]
B, O, P, N, F, L = "noise_brk", "spot_orb45", "apex_edge", "noise_brk", T.FB, T.LEAD

# name: (label, rules, kwargs for T.run)
V = {
    "base":        ("The live account as it traded on 17 Dec (volatility rule off)", T.LIVE, {}),
    "r60":         ("+ every book rests 60 min after its own loss (either side)", T.LIVE, dict(extra=T.rest(60))),
    "r60_side":    ("+ every book rests 60 min, only on the side it lost", T.LIVE, dict(extra=T.rest(60, same_side=True))),
    "r60_paper":   ("+ every book rests 60 min after its own recorded loss, taken by the account or not", T.LIVE, dict(extra=T.rest(60, paper=True))),
    "r30":         ("+ every book rests 30 min", T.LIVE, dict(extra=T.rest(30), mins=30)),
    "r45":         ("+ every book rests 45 min", T.LIVE, dict(extra=T.rest(45), mins=45)),
    "r90":         ("+ every book rests 90 min", T.LIVE, dict(extra=T.rest(90), mins=90)),
    "r120":        ("+ every book rests 120 min", T.LIVE, dict(extra=T.rest(120), mins=120)),
    "r60_brk":     ("+ only the Breakout book rests 60 min", T.LIVE, dict(extra=T.rest(60, only=(B,)))),
    "r60_orb":     ("+ only the Opening-range book rests 60 min", T.LIVE, dict(extra=T.rest(60, only=(O,)))),
    "r60_pb":      ("+ only the Pullback book rests 60 min", T.LIVE, dict(extra=T.rest(60, only=(P,)))),
    "r60_lead":    ("+ only the Leader rests 60 min (either side; today it rests on the side it lost)", T.LIVE, dict(extra=T.rest(60, only=(L,)))),
    "r60_fill":    ("+ only the Filler rests 60 min", T.LIVE, dict(extra=T.rest(60, only=(F,)))),
    "r60_fany":    ("+ rest 60 min, and the Filler may trade while a book rests (either side)", T.LIVE, dict(extra=T.rest(60), fill="any")),
    "r60_fside":   ("+ rest 60 min, and the Filler may trade while a book rests (the side that lost)", T.LIVE, dict(extra=T.rest(60), fill="side")),
    "r60_best":    ("+ rest 60 min, and the day's best book may trade while a book rests (either side)", T.LIVE, dict(extra=T.rest(60), stand="best")),
    "r60_bestside": ("+ rest 60 min, and the day's best book may trade while a book rests (the side that lost)", T.LIVE, dict(extra=T.rest(60), stand="best_side")),
    "r60_both":    ("+ rest 60 min, Filler and the day's best book may both stand in", T.LIVE, dict(extra=T.rest(60), fill="any", stand="best")),
    "fany":        ("no new rest; only the Filler's wider window", T.LIVE, dict(fill="any")),
    "best":        ("no new rest; only the day's best book after a loss", T.LIVE, dict(stand="best")),
    "s_base":      ("Volatility rule ON: the account as built on 15 Dec", T.SUMMIT, {}),
    "s_r60":       ("Volatility rule ON + every book rests 60 min", T.SUMMIT, dict(extra=T.rest(60))),
    "s_r60_fany":  ("Volatility rule ON + rest 60 min + Filler stands in", T.SUMMIT, dict(extra=T.rest(60), fill="any")),
    "s_r60_best":  ("Volatility rule ON + rest 60 min + day's best book stands in", T.SUMMIT, dict(extra=T.rest(60), stand="best")),
    "alpha":       ("conductor_alpha (six rules), for comparison", T.ALPHA, {}),
    "norules":     ("The five books with no account rule (Filler free), for comparison", (), {}),
}


def slim(w): return {k: v for k, v in w.items() if k not in ("ledger", "days")}


def score(name, by, ref, base):
    w = T.walk(by, D)
    o = {"label": V[name][0], "all": slim(w), "first20": slim(T.walk(by, H1)), "last20": slim(T.walk(by, H2)), "live14": slim(T.walk(by, T.LIVE_DAYS)),
         "no17": slim(T.walk(by, NO17)), "costs": slim(T.walk(by, D, 0.005)), "days": w["days"], "ledger": w["ledger"]}
    rr = [r for r in ref if r["rule"].startswith("REST")]
    o["rest_refused"] = {"n": len(rr), "losers": sum(r["ret_pct"] <= 0 for r in rr), "small": sum(0 < r["ret_pct"] < 20 for r in rr), "big": sum(r["ret_pct"] >= 20 for r in rr),
                         "by_book": {b: [sum(r["ret_pct"] <= 0 for r in rr if r["book"] == b), sum(r["ret_pct"] > 0 for r in rr if r["book"] == b)] for b in T.POOL}, "rows": rr}
    led = w["ledger"]
    for tag, pick in (("standin", lambda r: r["book"] not in T.POOL), ("filler", lambda r: r["book"] == T.FB)):
        x = [r for r in led if pick(r)]
        o[tag] = {"n": len(x), "lost": sum(r["pnl_rs"] <= 0 for r in x), "big": sum(r["ret_pct"] >= 20 for r in x), "sum_ret": round(sum(r["ret_pct"] for r in x), 1)}
    o["by_book"] = {b: [sum(1 for r in led if r["book"] == b), sum(r["pnl_rs"] <= 0 for r in led if r["book"] == b)] for b in sorted({r["book"] for r in led})}
    if base is not None:
        bd = {r["day"]: r for r in base["days"]}; diff = better = worse = 0; rows = []
        kb = {d: [T.key(t) for t in base["_by"].get(d) or []] for d in D}
        for r in w["days"]:
            if [T.key(t) for t in by.get(r["day"]) or []] != kb[r["day"]]:
                diff += 1; a, b = r["fresh_pct"], bd[r["day"]]["fresh_pct"]; better += a > b; worse += a < b
                rows.append({"day": r["day"], "base_pct": b, "new_pct": a, "base_trades": bd[r["day"]]["trades"], "new_trades": r["trades"], "base_lost": bd[r["day"]]["lost"], "new_lost": r["lost"]})
        o["vs_base"] = {"days_different": diff, "better": better, "worse": worse, "same_result": diff - better - worse, "rows": rows,
                        "x": round(w["end"] / base["all"]["end"], 4), "lost_change": w["lost"] - base["all"]["lost"], "trades_change": w["trades"] - base["all"]["trades"],
                        "x_first20": round(o["first20"]["end"] / base["first20"]["end"], 4), "x_last20": round(o["last20"]["end"] / base["last20"]["end"], 4),
                        "x_live14": round(o["live14"]["end"] / base["live14"]["end"], 4), "x_no17": round(o["no17"]["end"] / base["no17"]["end"], 4),
                        "x_costs": round(o["costs"]["end"] / base["costs"]["end"], 4), "sum_fresh_change": round(w["sum_fresh"] - base["all"]["sum_fresh"], 1)}
    return o


if __name__ == "__main__":
    t0 = time.time(); OUT = {"days": D, "kind": T.KIND, "live_days": T.LIVE_DAYS, "v": {}}; bases = {}
    for name, (label, rules, kw) in V.items():
        by, ref = T.run(rules, **kw)
        base = bases.get("s_base" if name.startswith("s_") and name != "s_base" else "base") if name not in ("base", "s_base") else None
        o = score(name, by, ref, base)
        if name in ("base", "s_base"): o["_by"] = by; bases[name] = o
        OUT["v"][name] = o; a = o["all"]; vb = o.get("vs_base") or {}
        print(f"{name:13s} lost {a['lost']:3d} of {a['trades']:3d} | up {a['up']:2d} down {a['down']:2d} | Rs {a['end']:>16,d} | x{vb.get('x', 1):<9} | days diff {vb.get('days_different', '-')}"
              f" better {vb.get('better', '-')} worse {vb.get('worse', '-')} | refused L/s/B {o['rest_refused']['losers']}/{o['rest_refused']['small']}/{o['rest_refused']['big']}"
              f" | stand-in {o['standin']['n']} ({o['standin']['lost']} lost) | filler {o['filler']['n']} ({o['filler']['lost']} lost) | x: first20 {vb.get('x_first20', '-')} last20 {vb.get('x_last20', '-')}"
              f" live14 {vb.get('x_live14', '-')} no17Dec {vb.get('x_no17', '-')} costs {vb.get('x_costs', '-')} | {round(time.time() - t0)} s", flush=True)
    _D = T.AK._D
    for b in ("c20_9y", T.LEAD):
        w = T.walk({d: _D[d]["books"].get(b, []) for d in D}, D); OUT["v"]["book_" + b] = {"label": b + " alone (its own recorded trades)", "all": slim(w), "days": w["days"]}
        print("book", b, slim(w)["lost"], "of", w["trades"], "Rs", w["end"])
    for o in bases.values(): o.pop("_by", None)
    json.dump(OUT, open(os.path.join(HERE, "result.json"), "w"), indent=0, default=str)
    print("done", round(time.time() - t0), "s")
