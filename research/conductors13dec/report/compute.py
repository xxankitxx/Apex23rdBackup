"""13 Dec 2026: figures for docs/132 (the ten-agent conductor study). Read-only; writes report/figures.json.
    py -3.13 research/conductors13dec/report/compute.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, "..", "winners"), os.path.join(ROOT, "..", "..")]
import common as C


def rwalk(tbd, dlist, rate=0.0, cap_limit=None, start=C.START):
    """a08's walk (copied, not imported: importing a08_robust/run.py runs it): charge per side, most premium per trade."""
    cap = float(start); n = lost = 0
    for d in dlist:
        for t in tbd.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            if e <= 0:
                continue
            lots = int(cap // (e * C.LOT * (1 + rate)))
            if cap_limit is not None:
                lots = min(lots, int(cap_limit // (e * C.LOT)))
            if lots < 1:
                continue
            q = lots * C.LOT
            pnl = q * (x - e) - rate * q * (e + x)
            cap += pnl; n += 1; lost += pnl <= 0
    return {"end_rs": round(cap), "trades": n, "lost": lost}, None


AD, LD = C.days(), C.live_days(); BIG = ("2026-10-27", "2026-11-17"); NB = [d for d in AD if d not in BIG]
H1, H2 = AD[:18], AD[18:]
POOLS = {
    "today's four": ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"],
    "today's three (no Breakout)": ["ts_c20_9y", "spot_orb45", "apex_edge"],
    "c20_9s + Pullback + Opening range": ["c20_9s", "apex_edge", "spot_orb45"],
    "c20_9s in the Leader's place (four)": ["c20_9s", "spot_orb45", "apex_edge", "noise_brk"],
    "c20_9y in the Leader's place (four)": ["c20_9y", "spot_orb45", "apex_edge", "noise_brk"],
    "c20_9s + Pullback (best pair)": ["c20_9s", "apex_edge"],
    "step-by-step 12 books": ["fade60x", "ts_c20_9y", "spot_orb45", "apex_edge", "p02_clock", "fade3x", "tp_c20_9y", "edge_gate_trail",
                              "t28_fill", "spot_pb45_r002", "n01_absorb", "n01_release"],
    "c20_9y alone under the account's rules": ["c20_9y"],
}
out = {"pools": {}, "books": {}}
for k, p in POOLS.items():
    tb = {d: C.account_trades(d, p) for d in AD}
    r = {}
    for lab, dl in (("all", AD), ("live", LD), ("no2big", NB), ("half1", H1), ("half2", H2)):
        w, _ = C.walk(tb, dlist=dl)
        r[lab] = {x: (round(w[x], 1) if isinstance(w[x], float) else w[x]) for x in
                  ("end_rs", "trades", "lost", "won", "up_days", "down_days", "worst_day_pct", "max_drawdown_pct")}
        if lab == "all":
            r["per_day"] = {d: round(v, 2) for d, v in w["per_day_pct"].items()}
    r["real"], _ = rwalk(tb, AD, rate=0.005, cap_limit=25e5)
    r["real_live"], _ = rwalk(tb, LD, rate=0.005, cap_limit=25e5)
    out["pools"][k] = {"pool": p, **r}
    print(k, r["all"]["end_rs"], r["all"]["trades"], r["all"]["lost"], "| live", r["live"]["end_rs"], r["live"]["trades"], r["live"]["lost"],
          "| real", r["real"], "| real live", r["real_live"], "| h2", r["half2"]["end_rs"], flush=True)
for b in ["c20_9y", "ts_c20_9y", "pgb_c20_9y", "c20_9s"]:
    w, _ = C.walk_book(b); wl, _ = C.walk_book(b, dlist=LD)
    out["books"][b] = {"all": [round(w["end_rs"]), w["trades"], w["lost"]], "live": [round(wl["end_rs"]), wl["trades"], wl["lost"]],
                       "per_day": {d: round(v, 2) for d, v in w["per_day_pct"].items()}}
json.dump(out, open(os.path.join(HERE, "figures.json"), "w"), indent=1)
print("written")
