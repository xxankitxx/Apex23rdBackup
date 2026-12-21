"""Final: the rules put forward, every figure, saved with AK.save. Writes summary.json."""
from lib import *
Z = "fade_switch"; A = AK.alpha(); late14 = lambda d, b, t: hr(t) >= 14
EX = exit_x(late14, "tpd", 3, M=5)
def sw(N): return based(multi(["edge_1113"], Z, "opp", N, refuse=["edge_1113"]))
F = {
 "r1_late_take": dict(xform=EX, how="Trades entered from 14:00 only: from minute 5 after entry, the option is sold at the bid the first second the bid is 3 % or more over the entry price. Nothing else changes."),
 "r2_edge_swap15": dict(base=sw(15), spec=AK.spec_with(Z), how="Edge (apex_edge) signals between 11:00 and 13:00 are not taken; instead fade_switch may trade the opposite side for 15 minutes after each such Edge paper entry. fade_switch trades at no other time."),
 "r3_edge_swap10": dict(base=sw(10), spec=AK.spec_with(Z), how="As r2 with a 10-minute window."),
 "r4_late_take_plus_swap15": dict(xform=EX, base=sw(15), spec=AK.spec_with(Z), how="r1 and r2 together."),
 "r5_late_take_plus_swap10": dict(xform=EX, base=sw(10), spec=AK.spec_with(Z), how="r1 and r3 together."),
}
only = os.environ.get("ONLY"); out = {}
pa = {r["day"]: r["day_pct"] for r in A["sc"]["day_by_day"]}; key = lambda x: (x["src"], round(float(x["t_in"])), round(float(x["exit"]), 2))
for nm, kw in F.items():
    if only and nm not in only.split(","): continue
    how = kw.pop("how"); by, ref = AK.run(**kw); o = AK.score(by, ref); t2 = AK.two(**kw); sc = AK.save(HERE, nm, by, how, ref)
    pn = {r["day"]: r["day_pct"] for r in sc["day_by_day"]}
    diff = [d for d in AK.K.DAYS if {key(x) for x in by[d]} != {key(x) for x in A["by"][d]}]
    na = sum(len({key(x) for x in A["by"][d]} - {key(x) for x in by[d]}) for d in diff); nn = sum(len({key(x) for x in by[d]} - {key(x) for x in A["by"][d]}) for d in diff)
    b = brief(nm, o, t2, how=how, days_changed=len(diff), days_better=sum(pn[d] > pa[d] for d in diff), days_worse=sum(pn[d] < pa[d] for d in diff),
              alpha_trades_changed_or_dropped=na, new_or_changed_trades=nn, worst_day_pct=o["worst_day_pct"],
              first18_rs=o["first18"]["end_rs"], last18_rs=o["last18"]["end_rs"], live10_rs=o["live10"]["end_rs"], costs_rs=o["real_costs"]["end_rs"], nobig_rs=o["no_big_days"]["end_rs"])
    out[nm] = b; print(AK.line(nm, o, t2)); print("    days changed", len(diff), "better", b["days_better"], "worse", b["days_worse"], "| alpha trades changed/dropped", na, "new/changed", nn, "| Rs", f"{b['end_rs']:,}")
p = os.path.join(HERE, "summary.json"); old = json.load(open(p)) if os.path.exists(p) else {}
old.setdefault("rules", {}).update(out); json.dump(old, open(p, "w"), indent=1)
