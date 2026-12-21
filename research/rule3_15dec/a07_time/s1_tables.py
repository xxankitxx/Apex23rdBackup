"""stage 1: the plain rule 3 (side that lost, 60 min): who it refuses, hour by hour and day kind by day kind."""
import json, time, collections
from a07 import *
t0 = time.time()
by0, _, sc0 = score(None); by3, ref3, sc3 = score(rule(60)); byk, refk, sck = score(R.rest_rule())
print(show(row("four", sc0, []))); print(show(row("rule3 side (mine)", sc3, ref3))); print(show(row("rule3 side (kit)", sck, refk)))
print(sc3["real_costs"] if not isinstance(sc3["real_costs"], dict) else "")
# what each refusal looked like
out = []
for x in ref3:
    pass
# need the trig time of each refusal: rerun with a recording rule
rec = []
base = rule(60)
def recrule(day, trig, m, t, closed, ctx):
    msg = base(day, trig, m, t, closed, ctx)
    if msg:
        f = R.fam(m["book"]); loss = [x for x in closed if (x.get("pnl_rs") or 0) <= 0 and R.fam(x["src"]) == f and x["rr"] == t["rr"] and trig < float(x["t_out"]) + 3600][-1]
        k = kind(day, trig); side = 1 if t["rr"] == "CE" else -1
        rec.append({"day": day, "hour": round(hr(trig), 2), "part": part(trig), "book": m["book"], "fam": f, "side": t["rr"], "ret_pct": round(100 * (float(t["exit"]) / float(t["entry"]) - 1), 1),
                    "expiry": day in EXP, "big_day": day in BIG, "er": round(k["er"], 2), "move_pct": round(k["move_pct"], 2), "rng_pct": round(k["rng_pct"], 2), "er60": round(k["er60"], 2),
                    "with_day_move": bool(side * k["move_pct"] > 0), "mins_since_loss": round((trig - float(loss["t_out"])) / 60, 1), "loss_hour": round(hr(loss["t_out"]), 2),
                    "held_min": round((float(t["t_out"]) - float(t["t_in"])) / 60, 1)})
    return msg
R.run(recrule)
print(len(rec), "refusals;", time.time() - t0, "s")
for x in rec: print(x)
def tab(title, keyf):
    g = collections.OrderedDict()
    for x in sorted(rec, key=lambda x: str(keyf(x))):
        c = g.setdefault(keyf(x), {"losers": 0, "winners": 0, "sum_ret": 0.0, "best": 0.0, "days": set()})
        c["losers" if x["ret_pct"] <= 0 else "winners"] += 1; c["sum_ret"] += x["ret_pct"]; c["best"] = max(c["best"], x["ret_pct"]); c["days"].add(x["day"])
    print("\n" + title)
    for k, c in g.items():
        c["days"] = len(c["days"]); c["sum_ret"] = round(c["sum_ret"], 1); print(f"  {str(k):<22} losers {c['losers']:>2} winners {c['winners']:>2} sum of returns {c['sum_ret']:>7} best winner refused {c['best']:>6} on {c['days']} days")
    return {str(k): v for k, v in g.items()}
T = {}
T["by_hour"] = tab("by clock hour of the refused signal", lambda x: int(x["hour"]))
T["by_part"] = tab("by part of day", lambda x: x["part"])
T["by_expiry"] = tab("expiry day?", lambda x: "expiry" if x["expiry"] else "other")
T["by_er"] = tab("trend so far (er>=0.5 = trending)", lambda x: "trending" if x["er"] >= 0.5 else "range")
T["by_er60"] = tab("last hour one-way (er60>=0.5)", lambda x: "one-way hour" if x["er60"] >= 0.5 else "choppy hour")
T["by_with"] = tab("signal with or against the day's move so far", lambda x: "with" if x["with_day_move"] else "against")
T["by_fam"] = tab("family", lambda x: x["fam"])
T["by_since"] = tab("minutes since the loss", lambda x: "0-15" if x["mins_since_loss"] < 15 else "15-30" if x["mins_since_loss"] < 30 else "30-45" if x["mins_since_loss"] < 45 else "45-60")
T["by_part_exp"] = tab("part x expiry", lambda x: x["part"] + (" expiry" if x["expiry"] else " other"))
# the four's own trades by hour for context
led = sc0["ledger"]; g = collections.OrderedDict()
for x in sorted(led, key=lambda x: hr(x["t_in"])):
    c = g.setdefault(int(hr(x["t_in"])), [0, 0]); c[0] += 1; c[1] += x["pnl_rs"] <= 0
print("\ntoday's four, trades by entry hour (trades, lost):", dict(g))
g2 = {}
for x in led:
    c = g2.setdefault("expiry" if x["day"] in EXP else "other", [0, 0]); c[0] += 1; c[1] += x["pnl_rs"] <= 0
print("today's four, expiry vs other (trades, lost):", g2)
json.dump({"refusals": rec, "tables": T, "four_by_hour": {str(k): v for k, v in g.items()}, "four_by_expiry": g2}, open(os.path.join(HERE, "s1_tables.json"), "w"), indent=1)
print(time.time() - t0, "s")
