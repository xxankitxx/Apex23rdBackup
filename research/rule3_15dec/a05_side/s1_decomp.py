"""Step 1: who are the losses and the refusals of rule 3 (side that lost, family, 60 min)? By side and by direction."""
import json, collections
import side as S
R, K = S.R, S.K
out = {}
by0, _, sc0 = S.score(None)
base = S.row("today's four", sc0, []); print(S.show(base))
by3, ref3, sc3 = S.score(R.rest_rule()); r3 = S.row("rule 3 side that lost (60, family)", sc3, ref3); print(S.show(r3))
# 1a. the account's trades without the rule: after a loss, what does the NEXT same-family same-side trade within 60 min do? split by side & direction
def tag(day, x):
    return {"side": x["rr"], "open": S.direction(day, x["t_in"], "open") * S.sgn(x["rr"]), "prev": S.direction(day, x["t_in"], "prev") * S.sgn(x["rr"]),
            "t30": S.direction(day, x["t_in"], "t30") * S.sgn(x["rr"])}
tab = collections.defaultdict(lambda: [0, 0, 0.0])
for d, trs in by0.items():
    for x in trs:
        g = tag(d, x); lose = (x["pnl_rs"] or 0) <= 0
        for k in ("side", "open", "prev", "t30"):
            c = tab[(k, g[k])]; c[0] += 1; c[1] += lose; c[2] += x["ret_pct"]
print("\nALL 257 trades of today's four by side / with(+1) or against(-1) the index direction at entry:  n, lost, sum of trade %")
for k in sorted(tab, key=str): print("  ", k, tab[k][0], tab[k][1], round(tab[k][2], 1))
out["all_trades_by_tag"] = {str(k): v for k, v in tab.items()}
# 1b. refusals of rule 3 tagged by the LOSER that caused them
def cause(day, r_time, book, side_, closed_day):
    return None
print("\nRefusals of rule 3 (each = a trade turned away), tagged by side and by the losing trade that caused the rest:")
refrows = []
state = {}
def spy(day, trig, m, t, closed, ctx):
    f = R.fam(m["book"])
    for x in reversed(closed):
        if trig >= float(x["t_out"]) + 3600.0: break
        if (x.get("pnl_rs") or 0) <= 0 and R.fam(x["src"]) == f and x["rr"] == t["rr"]:
            g = tag(day, x); lv = S.idx(day, x["t_in"]); now = S.idx(day, trig)
            refrows.append({"day": day, "book": m["book"], "side": t["rr"], "cand_ret": round(100 * (t["exit"] / t["entry"] - 1), 1),
                            "loser_ret": x["ret_pct"], "mins_since": round((trig - x["t_out"]) / 60, 1), **{"loser_" + k: v for k, v in g.items() if k != "side"},
                            "idx_vs_loser_entry": round((now - lv) * S.sgn(x["rr"]), 1),
                            "cand_open": S.direction(day, trig, "open") * S.sgn(t["rr"]), "cand_t30": S.direction(day, trig, "t30") * S.sgn(t["rr"])})
            return "rest"
    return None
R.run(spy)
for r in refrows: print("  ", r)
out["rule3_refusals"] = refrows
def split(key, f=lambda v: v):
    c = collections.defaultdict(lambda: [0, 0, 0.0])
    for r in refrows:
        k = f(r[key]); c[k][0] += 1; c[k][1] += r["cand_ret"] <= 0; c[k][2] += r["cand_ret"]
    return {str(k): v for k, v in c.items()}
print("\nrefusals split: n, losers, sum of %")
for key, f in (("side", lambda v: v), ("book", lambda v: v), ("loser_open", lambda v: v), ("loser_prev", lambda v: v), ("loser_t30", lambda v: v),
               ("cand_open", lambda v: v), ("cand_t30", lambda v: v), ("idx_vs_loser_entry", lambda v: "recovered" if v > 0 else "still wrong side"),
               ("mins_since", lambda v: "0-15" if v < 15 else "15-30" if v < 30 else "30-60")):
    s = split(key, f); out["split_" + key] = s; print("  ", key, s)
json.dump({"base": base, "rule3": r3, **out}, open(S.HERE + "/s1_decomp.json", "w"), indent=1, default=str)
