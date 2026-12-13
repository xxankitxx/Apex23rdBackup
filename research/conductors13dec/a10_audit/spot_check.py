"""a10: does dropping spot_in / signal_trig in build.py change the live-rules account? Adds them back from the raw files
and walks the same pools. py -3.13 research/conductors13dec/a10_audit/spot_check.py"""
import copy, json, os, pickle, sys
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, audit as A, rebuild as RB
OUTP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trades_with_spot.pkl")
base = C.load()
if not os.path.exists(OUTP):
    D = copy.deepcopy(base)
    for d, src, p in RB.files():
        J = json.load(open(p, encoding="utf-8"))
        for b, tr in D[d]["books"].items():
            raw = {(t.get("t_in"), t.get("key")): t for t in ((J.get(b) or {}).get("trades") or [])} if isinstance(J.get(b), dict) else {}
            for t in tr:
                r = raw.get((t["t_in"], t.get("key")))
                if r:
                    for k in ("spot_in", "signal_trig"):
                        if r.get(k) is not None:
                            t[k] = r[k]
    pickle.dump(D, open(OUTP, "wb"))
D2 = pickle.load(open(OUTP, "rb"))
pools = [["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"], ["c20_9y"], ["ts_c20_9y", "apex_edge", "fade3x", "p05_adaptive"],
         ["pgb_c20_9y", "apex_edge", "spot_orb45", "p05_adaptive"], ["c20_9y", "spot_orb45", "apex_edge", "noise_brk"]]
res = {}
for pool in pools:
    a, _ = A.my_walk({d: C.account_trades(d, pool) for d in A.DAYS})
    C.load.cache_clear(); C.load.__wrapped__  # noqa
    C_load = C.load
    C.load = lambda: D2
    b, _ = A.my_walk({d: C.account_trades(d, pool) for d in A.DAYS})
    C.load = C_load
    res[" + ".join(pool)] = {"as_pkl": [round(a["end_rs"]), a["trades"], a["lost"]], "with_spot_in": [round(b["end_rs"]), b["trades"], b["lost"]]}
    print(pool, res[" + ".join(pool)])
json.dump(res, open(os.path.join(os.path.dirname(OUTP), "spot_check_out.json"), "w"), indent=1)
