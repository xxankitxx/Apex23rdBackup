"""a10 audit, steps 2 and 3. Own whole-lot all-in walk (no common.py import for the money), compared to the rupee with
C.walk_book / C.walk_pool; then the live-rules account (C.account_trades) against the real live conductor trades.
    py -3.13 research/conductors13dec/a10_audit/audit.py"""
import json
import math
import os
import pickle
import sys

ROOT = r"D:\ApexOptions"
HERE = os.path.dirname(os.path.abspath(__file__))
LOT = 65                     # apex/config.py LOT_SIZE (read, not imported)
TRADES = pickle.load(open(os.path.join(ROOT, "research", "books12dec", "out", "trades.pkl"), "rb"))
DAYS = sorted(TRADES)
FOUR = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]


def my_walk(by_day):
    money, n, lost, skip, rows = 100000.0, 0, 0, 0, []
    for d in DAYS:
        for t in by_day.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            lots = math.floor(money / (e * LOT)) if e > 0 else 0
            if lots < 1:
                skip += 1
                continue
            p = lots * LOT * (x - e)
            money += p
            n += 1
            lost += p <= 0
            rows.append((d, t.get("src") or t.get("book"), e, x, lots, p, money))
    return {"end_rs": money, "trades": n, "lost": lost, "unaffordable": skip}, rows


def main():
    sys.path.insert(0, os.path.join(ROOT, "research", "conductors13dec"))
    import common as C                      # only to be checked against, never used for my own figures
    out = {"walk_book": {}, "walk_pool": {}, "hand_checks": [], "live_vs_account": {}}
    for b in ["ts_c20_9y", "c20_9y", "apex_edge", "spot_orb45", "noise_brk"]:
        mine, rows = my_walk({d: sorted(TRADES[d]["books"].get(b) or [], key=lambda t: t["t_in"]) for d in DAYS})
        s, _l = C.walk_book(b)
        out["walk_book"][b] = {"mine": mine, "common": {k: s[k] for k in ("end_rs", "trades", "lost", "unaffordable")},
                               "diff_rs": round(mine["end_rs"] - s["end_rs"], 4)}
        if b == "apex_edge":
            for r in (rows[0], rows[1], rows[len(rows) // 2]):
                d, _b, e, x, lots, p, after = r
                before = after - p
                out["hand_checks"].append({"book": b, "day": d, "money_before": round(before, 2), "entry": e, "exit": x,
                                           "lots": lots, "lots_check": math.floor(before / (e * 65)),
                                           "profit": round(p, 2), "profit_check": round(lots * 65 * (x - e), 2)})
    # pool: account trades taken from common (the live-rules simulator), money walked by me
    acc = {d: C.account_trades(d, FOUR) for d in DAYS}
    mine, rows = my_walk(acc)
    s, _l = C.walk_pool(FOUR)
    out["walk_pool"]["four"] = {"mine": mine, "common": {k: s[k] for k in ("end_rs", "trades", "lost", "unaffordable")},
                                "diff_rs": round(mine["end_rs"] - s["end_rs"], 4)}
    r = rows[-1]
    out["hand_checks"].append({"book": "account " + str(r[1]), "day": r[0], "money_before": round(r[6] - r[5], 2), "entry": r[2],
                               "exit": r[3], "lots": r[4], "lots_check": math.floor((r[6] - r[5]) / (r[2] * 65)),
                               "profit": round(r[5], 2), "profit_check": round(r[4] * 65 * (r[3] - r[2]), 2)})
    # step 3: account vs the real live conductor
    tot = {"live": 0, "sim": 0, "matched": 0}
    for d in [d for d in DAYS if TRADES[d]["src"] == "live"]:
        J = json.load(open(os.path.join(ROOT, "data", "paper", f"{d}.json"), encoding="utf-8"))
        live = [t for t in J["conductor"]["trades"] if t.get("exit") is not None]
        sim = acc[d]
        used, pairs, only_live, only_sim = set(), [], [], []
        for t in live:
            best = None
            for j, u in enumerate(sim):
                if j in used or u.get("src") != t.get("src") or u.get("rr") != t.get("rr"):
                    continue
                gap = abs(float(u["t_in"]) - float(t["t_in"]))
                if gap <= 120 and (best is None or gap < best[1]):
                    best = (j, gap)
            if best:
                used.add(best[0]); u = sim[best[0]]
                pairs.append({"src": t["src"], "rr": t["rr"], "time_in": t.get("time_in"), "t_gap_s": round(best[1], 1),
                              "live_entry": t["entry"], "sim_entry": u["entry"], "live_exit": t["exit"], "sim_exit": u["exit"],
                              "live_ret": t["ret_pct"], "sim_ret": round(float(u["ret_pct"]), 3)})
            else:
                only_live.append({"src": t.get("src"), "rr": t.get("rr"), "time_in": t.get("time_in"), "ret": t.get("ret_pct"),
                                  "reason": t.get("reason")})
        for j, u in enumerate(sim):
            if j not in used:
                only_sim.append({"src": u.get("src"), "rr": u.get("rr"), "time_in": u.get("time_in"), "ret": round(float(u["ret_pct"]), 3)})
        c = 1.0
        for t in live: c *= 1 + float(t["ret_pct"]) / 100
        c2 = 1.0
        for t in sim: c2 *= 1 + float(t["ret_pct"]) / 100
        out["live_vs_account"][d] = {"live_n": len(live), "sim_n": len(sim), "matched": len(pairs),
                                     "live_books": sorted({str(t.get("src")) for t in live}),
                                     "live_day_pct": round(100 * (c - 1), 2), "sim_day_pct": round(100 * (c2 - 1), 2),
                                     "pairs": pairs, "only_live": only_live, "only_sim": only_sim}
        tot["live"] += len(live); tot["sim"] += len(sim); tot["matched"] += len(pairs)
    out["live_vs_account_total"] = tot
    json.dump(out, open(os.path.join(HERE, "audit_out.json"), "w"), indent=1, default=str)
    for k, v in out["walk_book"].items():
        print(k, round(v["mine"]["end_rs"]), v["mine"]["trades"], v["mine"]["lost"], "common", round(v["common"]["end_rs"]), v["common"]["trades"], "diff", v["diff_rs"])
    v = out["walk_pool"]["four"]
    print("pool", round(v["mine"]["end_rs"]), v["mine"]["trades"], v["mine"]["lost"], "common", round(v["common"]["end_rs"]), "diff", v["diff_rs"])
    for h in out["hand_checks"]: print(h)
    print(tot)
    for d, v in out["live_vs_account"].items():
        print(d, "live", v["live_n"], "sim", v["sim_n"], "matched", v["matched"], v["live_books"], "live%", v["live_day_pct"], "sim%", v["sim_day_pct"])
        for x in v["only_live"]: print("   only live", x)
        for x in v["only_sim"]: print("   only sim ", x)


if __name__ == "__main__":
    main()
