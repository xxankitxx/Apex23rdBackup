"""Runs the REAL publisher lines (engine_main.py 3890-3918, copied at run time, not retyped) on stub positions,
and summit_policy.plan_for, to get the exact fields the page receives for each source book / plan."""
import sys, json, datetime, textwrap, types
sys.path.insert(0, "D:/ApexOptions")
from apex import config
from apex.engine import summit as summit_mod, summit_policy
src = open("D:/ApexOptions/apex/engine_main.py", encoding="utf-8").read().split("\n")
a = next(i for i, l in enumerate(src) if "fut_now, stop = ctx.get(\"fut\"), p.get(\"stop_fut\")" in l)
b = next(i for i, l in enumerate(src) if "tuple(sp.get(\"pb_flatten\") or (23, 59))))" in l)
code = compile(textwrap.dedent("\n".join(src[a:b + 1])), "publisher-lines", "exec")
def fnum(x, n=2):
    return None if x is None else round(float(x), n)
IST = config.IST
def publish(srcbook, day, hhmm, expiry, ep_type="SPOT-PULLBACK", pb=True, rules=None, features=("entry", "plan", "pressure"), extra=None):
    now_dt = datetime.datetime(*day, *hhmm, tzinfo=IST)
    p = dict(key=f"NIFTY|OPT|{expiry}|25000|CE", rr="CE", strike=25000, dir=1, entry=100.0, qty=975, t_in=now_dt.timestamp() - 300,
             src=srcbook, expiry=expiry, ep_type=ep_type, stop_fut=24950.0, stop_spot=24940.0, plan_day=now_dt.date().isoformat())
    if pb: p["pb"] = {"x": 1}
    if rules: p["rules"] = rules
    p.update(extra or {})
    p["plan_day"] = now_dt.date().isoformat()          # ManagedSummit sets p["plan_day"] = self.day (ISO string)
    p["exit_plan"] = summit_policy.plan_for(p) if "plan" in features else "source"
    books = {n: types.SimpleNamespace(p=config.VARIANTS[n]) for n in ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")}
    self = types.SimpleNamespace(books=books, now_dt=now_dt, now_s=now_dt.timestamp())
    champ = types.SimpleNamespace(p={})
    pos = dict(p); ctx = {"fut": 25010.0, "spot": 25000.0}
    g = dict(self=self, p=p, pos=pos, ctx=ctx, champ=champ, config=config, summit_mod=summit_mod, fnum=fnum, last=p.get("last", p["entry"]))
    exec(code, g)
    keep = ("src", "exit_plan", "stop_pts", "on_spot", "lock_pct", "lock_trail_pct", "premium_stop_pct", "premium_target_pct", "time_exit", "rules", "d_star", "lock_armed", "lock_floor")
    out = {k: pos.get(k) for k in keep if k in pos}
    out.update(rr="CE", strike=25000, qty=975, entry=100.0, key=p["key"], t_in=p["t_in"])
    return out
print("plan_day type in engine: ManagedSummit sets p['plan_day']=self.day; plan_for compares p['expiry'] == p['plan_day']")
N, X = (2026, 12, 23), (2026, 12, 24)          # a normal day, and the expiry day of 2026-12-24
council = dict(book="council", mode="normal", sl_pct=12.0, sl_px=88.0, hold_s=900, held_s=300.0, clock_left_s=600.0, flat_at="15:20",
               peak_bid=104.0, peak_pct=4.0, trail_pts=18.0, trail_px=24990.0, floor_px=None, pt_armed=False)
cases = {
 "Pullback impulse, normal day (premium plan)": publish("apex_edge", N, (10, 30), "2026-12-24"),
 "Filler impulse, normal day (premium plan)": publish("spot_pb45", N, (10, 30), "2026-12-24"),
 "Pullback impulse, expiry day (structure plan)": publish("apex_edge", X, (10, 30), "2026-12-24"),
 "Filler impulse, expiry day (structure plan)": publish("spot_pb45", X, (10, 30), "2026-12-24"),
 "Pullback non-impulse (source)": publish("apex_edge", N, (10, 30), "2026-12-24", ep_type="SPOT-RETEST", pb=False),
 "Opening range (source), normal": publish("spot_orb45", N, (10, 30), "2026-12-24", ep_type="ORB", pb=False),
 "Opening range (source), expiry day": publish("spot_orb45", X, (10, 30), "2026-12-24", ep_type="ORB", pb=False),
 "Leader (source, council rules)": publish("ts_c20_9y", N, (10, 30), "2026-12-24", ep_type="COUNCIL", pb=False, rules=council),
 "Leader (source), rules not yet published": publish("ts_c20_9y", N, (10, 30), "2026-12-24", ep_type="COUNCIL", pb=False),
 "Breakout (source, council rules), expiry day": publish("noise_brk", X, (10, 30), "2026-12-24", ep_type="COUNCIL", pb=False, rules=dict(council, mode="expiry", flat_at="15:00")),
 "Leader, premium stop crossed (bid 86 < stop 88)": publish("ts_c20_9y", N, (10, 30), "2026-12-24", ep_type="COUNCIL", pb=False, rules=council, extra={"last": 86.0}),
 "Structure plan, spot stop crossed": publish("spot_pb45", X, (10, 30), "2026-12-24", extra={"stop_spot": 25003.0}),
 "Leader, no plan feature": publish("ts_c20_9y", N, (10, 30), "2026-12-24", ep_type="COUNCIL", pb=False, rules=council, features=("entry",)),
}
json.dump(cases, open(sys.argv[1], "w"), indent=1, default=str)
for k, v in cases.items():
    print(k, "->", {x: v[x] for x in v if x not in ("rules", "key", "t_in", "rr", "strike", "qty", "entry")})
