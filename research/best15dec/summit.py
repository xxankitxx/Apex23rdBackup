"""15 Dec 2026 (owner): conductor_summit on all 38 days (36 taped + 14, 15 Dec), carried money and 'not more than Rs 1,00,000 at the start of a day'.
Read-only. -> summit38.json     py -3.13 research/best15dec/summit.py"""
import json, os, sys
import akit as AK, rebuild3 as R3
K, BK = AK.K, AK.BK; HERE = os.path.dirname(os.path.abspath(__file__)); DAYS = list(K.DAYS) + AK.NEW; LOT = 65; START = 100000.0
EIGHT = [k for k in R3.S if k != "seqC"]; SUMMIT = AK.both(*[R3.S[k] for k in EIGHT])
src = lambda t: t.get("src") or t.get("book")

def walk(by, mode, rate=0.0):
    """mode 'carry': all the money carried. 'cap': each morning the trading money is at most Rs 1,00,000, the rest is set aside for good;
    after a losing day the next day starts with what is left. 'refill': as cap, but a short day is topped up to Rs 1,00,000 from the money set aside."""
    pot, bank, rows, days = START, 0.0, [], []
    for d in DAYS:
        if mode != "carry":
            if pot > START: bank += pot - START; pot = START
            elif mode == "refill" and pot < START: x = min(START - pot, bank); bank -= x; pot += x
        p0 = pot; n = l = 0
        for t in by.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"]); lots = int(pot // (e * LOT * (1 + rate)))
            if e <= 0 or lots < 1: continue
            q = lots * LOT; pnl = q * (x - e) - rate * q * (e + x); pot += pnl; n += 1; l += pnl <= 0
            rows.append({"day": d, "t_in": t["t_in"], "t_out": t["t_out"], "book": src(t), "side": t["rr"], "strike": t["strike"], "entry": e, "exit": x, "ret_pct": round(100 * (x / e - 1), 2),
                         "reason": t.get("reason"), "lots": lots, "pnl_rs": round(pnl), "pot_after": round(pot), "total_after": round(pot + bank)})
        days.append({"day": d, "start": round(p0), "end": round(pot), "day_rs": round(pot - p0), "day_pct": round(100 * (pot / p0 - 1), 2) if p0 > 0 else 0.0, "trades": n, "lost": l, "aside": round(bank), "total": round(pot + bank)})
    return {"end_total": round(pot + bank), "trades": len(rows), "lost": sum(r["pnl_rs"] <= 0 for r in rows), "up_days": sum(x["day_rs"] > 0 for x in days), "down_days": sum(x["day_rs"] < 0 for x in days),
            "flat_days": sum(x["day_rs"] == 0 for x in days), "worst_day": min(days, key=lambda x: x["day_rs"]), "best_day": max(days, key=lambda x: x["day_rs"]), "lowest_start": min(x["start"] for x in days), "days": days, "rows": rows}

ACC = {"conductor_summit": dict(extra=SUMMIT, xform=R3.late_take()), "conductor_alpha": dict(), "today's four": dict(spec=BK.CONDUCTORS["four"], base=lambda *a: None),
       "c20_9y alone": None}
if __name__ == "__main__":
    OUT = {}
    for nm, kw in ACC.items():
        if kw is None: _D = BK.C.load(); by, ref = {d: _D[d]["books"].get("c20_9y", []) for d in DAYS}, []     # the book's own paper record, as in earlier reports
        else: by, ref = AK.run(days=DAYS, **kw)
        o = {"refused": ref if nm == "conductor_summit" else []}
        for mode in ("carry", "cap", "refill"): o[mode] = walk(by, mode)
        o["cap_costs"] = walk(by, "cap", 0.005); o["refill_costs"] = walk(by, "refill", 0.005)
        if nm == "conductor_summit":
            o["books"] = {}
            for d in DAYS:
                for t in by.get(d) or []:
                    b = o["books"].setdefault(src(t), [0, 0, 0.0]); b[0] += 1; b[1] += float(t["exit"]) <= float(t["entry"]); b[2] += 100 * (float(t["exit"]) / float(t["entry"]) - 1)
        OUT[nm] = o
        print(f"{nm:18s} carry {o['carry']['lost']}/{o['carry']['trades']} Rs {o['carry']['end_total']:,} | cap {o['cap']['lost']}/{o['cap']['trades']} Rs {o['cap']['end_total']:,} up {o['cap']['up_days']} down {o['cap']['down_days']} low start {o['cap']['lowest_start']:,} | refill Rs {o['refill']['end_total']:,} | costs cap Rs {o['cap_costs']['end_total']:,} refill Rs {o['refill_costs']['end_total']:,}", flush=True)
    json.dump(OUT, open(os.path.join(HERE, "summit38.json"), "w"), indent=1, default=str)
    s = OUT["conductor_summit"]["cap"]; print("worst", s["worst_day"], "\nbest", s["best_day"]); print("books", OUT["conductor_summit"]["books"])
