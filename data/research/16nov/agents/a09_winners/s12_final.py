"""s12: every number quoted for the proposal, from the engine's own account simulator (lab.account / lab.compare).

PROPOSAL (arbitration by day type): the pool's first book is st15_c20_9y on a normal day and tp_c20_9y on an expiry
day. Both are existing shadow twins of c20_9y with the same entries; only the exit differs.
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

REST = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]
POOL = ["st15_c20_9y", "tp_c20_9y", "c20_9y"] + REST
LAST5 = lab.DISCOVERY[-5:]


def admit_daytype(trig, m, t, taken, books):
    """the ONE condition: st15_c20_9y stands aside on an expiry day (then tp_c20_9y, next in the order, takes the tie)."""
    w = t.get("weather_trig") or {}
    if m["book"] == "st15_c20_9y":
        if w.get("expiry_day") is None:
            return "photograph item missing"
        if w["expiry_day"]:
            return "expiry day: tp_c20_9y owns the trade"
    return None


def show(name, res, base):
    print("==", name)
    s = lab.summary(res, show=True)
    c = lab.compare(res, base)
    print("   last five sessions %+.1f;  26 Oct %+.1f;  27 Oct %+.1f" % (sum(s["by_day"][d] for d in LAST5), s["by_day"]["2026-10-26"], s["by_day"]["2026-10-27"]))
    return s, c


base = lab.account()
print("== BASELINE: the live account")
sb = lab.summary(base, show=True)
print("   last five sessions %+.1f" % sum(sb["by_day"][d] for d in LAST5))
print()
P = lab.account(members=POOL, admit=admit_daytype)
sP, cP = show("PROPOSAL: pool %s, st15_c20_9y refused when w['expiry_day']" % POOL, P, base)
n_changed = 0
for day in lab.DISCOVERY:
    a = {(round(x["trigger_t"]), x["key"]): x for x in P[day]["trades"]}
    b = {(round(x["trigger_t"]), x["key"]): x for x in base[day]["trades"]}
    for k in set(a) | set(b):
        xa, xb = a.get(k), b.get(k)
        if not (xa and xb and abs(xa["exit"] - xb["exit"]) < 1e-9 and xa["t_out"] == xb["t_out"]):
            n_changed += 1
print("   account trades that differ from the baseline:", n_changed)
print("   trades owned by tp_c20_9y: %d on %d days;  by st15_c20_9y: %d on %d days" % (
    sP["owners"].get("tp_c20_9y", 0), sum(any(x["src"] == "tp_c20_9y" for x in P[d]["trades"]) for d in P),
    sP["owners"].get("st15_c20_9y", 0), sum(any(x["src"] == "st15_c20_9y" for x in P[d]["trades"]) for d in P)))
print()
show("the same pool order WITHOUT the condition (st15 wins every tie, tp never used)", lab.account(members=POOL), base)
print()
S, cS = show("HALF 1: st15_c20_9y first (normal days change), pool ['st15_c20_9y'] + live pool", lab.account(members=["st15_c20_9y"] + lab.LIVE_POOL), base)
print()
T, cT = show("HALF 2: tp_c20_9y first (expiry days change), pool ['tp_c20_9y'] + live pool", lab.account(members=["tp_c20_9y"] + lab.LIVE_POOL), base)
print()
print("== sensitivity to the rest of the pool (the same day-type condition)")
for name, mem, ref in (("only the two twins", ["st15_c20_9y", "tp_c20_9y"], ["c20_9y"]),
                       ("twins + c20_9y + c20_9s", ["st15_c20_9y", "tp_c20_9y", "c20_9y", "c20_9s"], ["c20_9y", "c20_9s"]),
                       ("twins + pool without c20_9t", ["st15_c20_9y", "tp_c20_9y", "c20_9y", "c20_9s", "c20_9v", "c20_9x"], ["c20_9y", "c20_9s", "c20_9v", "c20_9x"])):
    r = lab.account(members=mem, admit=admit_daytype)
    r0 = lab.account(members=ref)
    c = lab.compare(r, r0, show=False)
    print(f"   {name:28s}: {lab.summary(r)['sum_pct']:+8.1f} against {lab.summary(r0)['sum_pct']:+8.1f} for the same pool with c20_9y's exits: "
          f"change {c['sum_diff']:+.1f}, better {c['better']}, worse {c['worse']}, p {c['p_signflip']:.3f}")

print()
print("== information only (NOT proposed): the near-miss of s11 stacked on the proposal: on expiry days c20_9e owns when er_day >= 0.08")


def admit_stack(trig, m, t, taken, books):
    w = t.get("weather_trig") or {}
    msg = admit_daytype(trig, m, t, taken, books)
    if msg:
        return msg
    hi = bool(w.get("expiry_day")) and (w.get("er_day") is not None) and w["er_day"] >= 0.08
    if m["book"] == "c20_9e":
        return None if hi else "c20_9e only on expiry days with er_day >= 0.08"
    if hi:
        import arb
        if arb.has_twin("c20_9e", trig, t.get("key")):
            return "c20_9e owns this trigger"
    return None


show("stack", lab.account(members=POOL + ["c20_9e"], admit=admit_stack), base)

print()
print("== information only: is the er_day asymmetry there on NORMAL days too? (c20_9t and fx_c20_9y as the quick sibling)")
import arb
for q, strict in (("c20_9t", False), ("fx_c20_9y", True)):
    mem = lab.LIVE_POOL + ([q] if q not in lab.LIVE_POOL else [])
    for name, fn in (("normal day AND er_day >= 0.08", lambda w, t, k: (not w["expiry_day"]) and w["er_day"] >= 0.08),
                     ("normal day AND er_day < 0.08", lambda w, t, k: (not w["expiry_day"]) and w["er_day"] < 0.08)):
        r = lab.account(members=mem, admit=arb.make_admit(fn, quick=q, strict=strict))
        c = lab.compare(r, base, show=False)
        print(f"   {q:10s} owns when {name:30s}: change {c['sum_diff']:+7.1f}, better {c['better']}, worse {c['worse']}, p {c['p_signflip']:.3f}")
