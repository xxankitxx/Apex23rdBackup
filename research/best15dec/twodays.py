"""15 Dec 2026 (owner): the best performer on 14 and 15 Dec (live days after the 36). Read-only. Writes twodays.json."""
import json, os, sys, time
sys.argv = sys.argv[:1]
import numpy as np
import bkit as BK, bverify as V
K, fam, loss = BK.K, BK.fam, BK.loss; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"; FB = "spot_pb45"
sys.path.insert(0, os.path.join(ROOT, "research", "greeks15dec")); sys.path.insert(0, os.path.join(ROOT, "research", "books12dec"))
import feat as GF
NEW = ["2026-12-14", "2026-12-15"]; D = BK.C.load(); LIVE = {}
for d in NEW:
    J = json.load(open(os.path.join(ROOT, "data", "paper", d + ".json"), encoding="utf-8")); books = {}
    for b, x in J.items():
        if not isinstance(x, dict) or "trades" not in x: continue
        tr = [dict(t) for t in x["trades"] if t.get("exit") is not None and t.get("rr") in ("CE", "PE") and t.get("ret_pct") is not None and t.get("t_in")]
        books[b] = sorted(tr, key=lambda t: t["t_in"])
    LIVE[d] = books.get("conductor", [])
    D[d] = {"src": "live", "books": {b: v for b, v in books.items() if b in K.BOOKS}}
    for b in ("ts_c20_9y", "c20_9y"):
        for t in D[d]["books"].get(b, []):
            f = GF.features(d, t)
            if f: BK.FE[(d, b, round(float(t["t_in"])))] = f
    print(d, "books", len(D[d]["books"]), {b: len(D[d]["books"].get(b, [])) for b in ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", FB)}, "live account trades", len(LIVE[d]),
          "Leader iv", [round(BK.FE.get((d, "ts_c20_9y", round(float(t["t_in"]))), {}).get("iv", float("nan")), 2) for t in D[d]["books"].get("ts_c20_9y", [])], flush=True)
import flat as FLT
ACC = dict(FLT.ACC); XF = {"": None, " + sell at minute 10 if under +3 %": FLT.timecheck(10, 3), " + sell at minute 20 if 5 %+ down": FLT.timecheck(20, -5)}
hm = lambda t: time.strftime("%H:%M", time.gmtime(float(t) + 19800)); OUT = {"accounts": {}, "live": {}}
for a in ("four", "BG", "fill", "top"):
    for xn, xf in XF.items():
        if xn and a != "top": continue
        by, ref = {}, []
        for d in NEW:
            by[d], r = BK.account_day(d, ACC[a][0], ACC[a][1], xf); ref += [x for x in r if "filler outside" not in x["rule"]]
        s, rows, per = K._walk(by, NEW)
        OUT["accounts"][a + xn] = {"sum": s, "days": per if not isinstance(per, dict) else per, "ledger": rows, "refused": ref}
        print("\n==", a + xn, {k: s[k] for k in ("end_rs", "trades", "lost")})
        for r in rows: print("  ", r["day"], hm(r["t_in"]), hm(r["t_out"]), r["book"], r["side"], r["strike"], round(r["entry"], 2), round(r["exit"], 2), r["ret_pct"], r["money_after"])
        for r in ref: print("   refused", r)
for d in NEW:
    OUT["live"][d] = [{k: t.get(k) for k in ("t_in", "t_out", "rr", "strike", "entry", "exit", "ret_pct", "src", "book", "reason")} for t in LIVE[d]]
    print("\nLIVE account", d); [print("  ", hm(t["t_in"]), hm(t["t_out"]), t.get("src") or t.get("book"), t["rr"], t["strike"], t["entry"], t["exit"], t["ret_pct"]) for t in LIVE[d]]
json.dump(OUT, open(os.path.join(HERE, "twodays.json"), "w"), indent=1, default=str)
