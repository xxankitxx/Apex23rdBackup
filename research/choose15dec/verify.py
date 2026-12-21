"""15 Dec 2026: the lead's own check of the ten agents' figures. Read-only; writes verify.json in this folder.
1. Ledger audit of every saved rule: each trade is a real trade of that book that day, no two trades overlap, the money walk recomputes.
2. Own re-build of the leading rules straight from the kit."""
import glob, json, os, sys
os.environ.setdefault("APEX_PORT", "8980")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = {"audit": {}, "own": {}}

def real(day):
    return {(t["book"], round(float(t["entry"]), 2), round(float(t["exit"]), 2)) for t in K.trades(day)}

for f in ([] if os.environ.get("SKIP_AUDIT") else sorted(glob.glob(os.path.join(HERE, "a*", "*.json")))):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    if not isinstance(d, dict) or "ledger" not in d or "all36" not in d:
        continue
    led = d["ledger"]; miss = over = 0; cap = float(K.START); last = {}
    for r in led:
        if (r["book"], round(r["entry"], 2), round(r["exit"], 2)) not in real(r["day"]):
            miss += 1
        ti, to = r.get("t_in"), r.get("t_out")
        if ti is not None and r["day"] in last and last[r["day"]] is not None and float(ti) < float(last[r["day"]]) - 1e-6:
            over += 1
        last[r["day"]] = to
        lots = int(cap // (r["entry"] * K.LOT))
        if lots >= 1:
            cap += lots * K.LOT * (r["exit"] - r["entry"])
    name = os.path.relpath(f, HERE).replace("\\", "/")
    out["audit"][name] = {"trades": len(led), "not_real": miss, "overlaps": over, "walk": round(cap), "file": d["all36"]["end_rs"], "ok": miss == 0 and over == 0 and abs(round(cap) - d["all36"]["end_rs"]) <= 2}
    a = out["audit"][name]
    print(f"{'OK ' if a['ok'] else 'BAD'} {name:75s} n {a['trades']:4d} notreal {miss:3d} overlap {over:3d} walk {a['walk']:>15,d} file {a['file']:>15,d}")

EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")
REST = ["spot_orb45", "apex_edge", "noise_brk"]
def tod(trig):
    return (float(trig) + 19800) % 86400 / 3600.0

def run(name, fn):
    by = {d: fn(d) for d in K.DAYS}
    sc = K.save(HERE, "own_" + name, by, "lead's own re-build: " + name)
    out["own"][name] = {k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10", "days_better_than_four", "days_worse_than_four")}
    print(K.line(name, sc), "| first18", sc["first18"]["end_rs"], "| nobig", sc["no_big_days"]["end_rs"], "| costs live", sc["real_costs_live10"]["end_rs"])

def lead_acc(day, lead):
    if lead == "ts_c20_9y":
        return K.account(day, K.FOUR)
    return K.account(day, [lead] + REST, admit=lambda trig, m, t, closed, books: K.live_rule(day, m, t, closed, trig, lead=lead))

run("four", lambda d: K.account(d, K.FOUR))
run("c20_9y_alone", lambda d: K.account(d, ["c20_9y"], admit=lambda *a: None))
run("c20_9s_leader", lambda d: lead_acc(d, "c20_9s"))
run("A_expiry_ts_else_c20_9s", lambda d: lead_acc(d, "ts_c20_9y" if d in EXP else "c20_9s"))

def clockB(day, cut=11.0, keep_exp=False):
    if keep_exp and day in EXP:
        return K.account(day, K.FOUR)
    def admit(trig, m, t, closed, books):
        b = m["book"]
        if b == "fx_c20_9y" and tod(trig) >= cut: return "clock"
        if b == "c20_9s" and tod(trig) < cut: return "clock"
        return K.live_rule(day, m, t, closed, trig, lead=b if b in ("fx_c20_9y", "c20_9s") else ("fx_c20_9y" if tod(trig) < cut else "c20_9s"))
    return K.account(day, ["fx_c20_9y", "c20_9s"] + REST, admit=admit)
run("B_fx_before_11_then_c20_9s", clockB)
run("B_with_ts_on_expiry", lambda d: clockB(d, keep_exp=True))

def rest(day, mins, who=("ts_c20_9y",)):
    def admit(trig, m, t, closed, books):
        if m["book"] in who:
            runl = 0
            for x in closed:
                if x.get("src") != m["book"]: continue
                if (x.get("pnl_rs") or 0) <= 0:
                    runl += 1
                    if runl >= 2:
                        if trig < float(x["t_out"]) + 60.0 * mins: return "rested"
                        runl = 0
                else: runl = 0
        return K.live_rule(day, m, t, closed, trig)
    return K.account(day, K.FOUR, admit=admit)
run("leader_rests_60m_after_2_losses", lambda d: rest(d, 60))
run("leader_rests_30m_after_2_losses", lambda d: rest(d, 30))
run("leader_rests_120m_after_2_losses", lambda d: rest(d, 120))

def sched(day, off):
    def admit(trig, m, t, closed, books):
        h = tod(trig)
        for bk, a, b in off:
            if m["book"] == bk and a <= h < b: return "off the list"
        return K.live_rule(day, m, t, closed, trig)
    return K.account(day, K.FOUR, admit=admit)
run("clock_leader_off_10_12", lambda d: sched(d, [("ts_c20_9y", 10, 12)]))
run("clock_a07_best", lambda d: sched(d, [("ts_c20_9y", 10, 12), ("noise_brk", 0, 12)]))
json.dump(out["own"], open(os.path.join(HERE, "verify_own.json"), "w"), indent=1)
