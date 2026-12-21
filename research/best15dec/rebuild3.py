"""15 Dec 2026: rebuilds of the remaining agent rules, the rules together, and checks. Read-only. -> rebuild3.json, stackcards/"""
import json, os, sys
import numpy as np
import akit as AK
import rebuild2 as R2
K = AK.K; HERE = os.path.dirname(os.path.abspath(__file__)); sec = R2.sec
_F = {}
def fser(day):
    if day not in _F:
        f = AK.tape(day); a = np.asarray(f["fmid"], float).copy(); last = np.nan
        for i in range(len(a)):
            if np.isfinite(a[i]): last = a[i]
            else: a[i] = last
        k = int(np.argmax(np.isfinite(a))); a[:k] = a[k]; _F[day] = (float(f["t_open"]), a)
    return _F[day]
def at(day, trig):
    t0, a = fser(day); i = int(min(max(trig - t0, 0), len(a) - 1)); return a, i

def m1(pts=25, mins=15):                   # Pullback: future moved 25+ points against the trade in the last 15 min
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "apex_edge": return None
        a, i = at(day, trig); s = 1 if t["rr"] == "CE" else -1
        return "against the move" if s * (a[i] - a[max(i - 60 * mins, 0)]) < -pts else None
    return r
def m2(jump=9, short=27):                  # Breakout: 9+ point one-minute jump while 27+ points short of the 15-min extreme on its side
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "noise_brk": return None
        a, i = at(day, trig); s = 1 if t["rr"] == "CE" else -1; w = a[max(i - 900, 0):i + 1]
        return "pop inside a pullback" if s * (a[i] - a[max(i - 60, 0)]) >= jump and ((w.max() - a[i]) if s > 0 else (a[i] - w.min())) >= short else None
    return r
def m3(top=0.9):                           # Leader calls: none in the top tenth of the day's range so far
    def r(day, trig, m, t, closed, ctx):
        if AK.fam(m["book"]) != "Leader" or t["rr"] != "CE": return None
        a, i = at(day, trig); h, l = a[:i + 1].max(), a[:i + 1].min()
        return "call at the day's high" if (a[i] - l) / max(h - l, 1e-9) >= top else None
    return r
def seqB_agent():                          # Breakout cheaper than the sale of the account's LAST trade on that side, when that was the same strike
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "noise_brk": return None
        ss = [x for x in closed if x["rr"] == t["rr"]]
        return "Breakout cheaper re-entry" if ss and float(ss[-1].get("strike", -1)) == float(t["strike"]) and float(t["entry"]) < float(ss[-1]["exit"]) else None
    return r
def late_take(hh=14.0, M=5, X=3.0):        # trades entered from 14:00: from minute 5, sold at the bid the first second it is 3 %+ over entry
    def xf(day, book, t):
        if sec(t["t_in"]) < hh * 3600: return t
        b = AK.path(day, t)
        if b is None: return t
        e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"])))
        for s in range(int(M * 60), min(n, len(b))):
            if np.isfinite(b[s]) and b[s] >= e * (1 + X / 100.0):
                t2 = dict(t); to = float(t["t_in"]) + s; t2.update(exit=float(b[s]), t_out=to, _out=to, ret_pct=round(100 * (b[s] / e - 1), 3), reason="LATE_TAKE")
                if t.get("qty") and t.get("pnl_rs") is not None: t2["pnl_rs"] = round((float(b[s]) - e) * float(t["qty"]), 2)
                return t2
        return t
    return xf

S = {"seqA": R2.s2_A(), "seqB": R2.s2_B(), "seqC": R2.s2_C(), "day1": R2.d5_1(), "crowdA": R2.c3_A(), "crowdB": R2.c3_B(), "m1": m1(), "m2": m2(), "m3": m3()}
def go(name, extra=None, xform=None, save=None):
    by, ref = AK.run(extra=extra, xform=xform); o = AK.score(by, ref); t2 = AK.two(extra=extra, xform=xform)
    if save: AK.save(os.path.join(HERE, "stackcards"), name, by, save, ref)
    print(AK.line(name[:34], o, t2), "Rs cr", round(o["all36"]["end_rs"] / 1e7), flush=True)
    new = [r for r in ref if (r["day"], r["time"], r["book"]) not in AK.alpha()["keys"]]
    return {"score": o, "two": t2, "new_refused": new}
if __name__ == "__main__":
    OUT = {}; A = AK.alpha(); AK.save(os.path.join(HERE, "stackcards"), "alpha", A["by"], "conductor_alpha", A["ref"])
    OUT["m1"] = go("m1 pullback against the move", m1()); OUT["m2"] = go("m2 breakout pop in a pullback", m2()); OUT["m3"] = go("m3 leader call at the high", m3())
    OUT["seqB_agent"] = go("seqB (agent's reading)", seqB_agent()); OUT["late_take"] = go("late take from 14:00", xform=late_take())
    for k in S: OUT[k] = go(k, S[k])
    st = lambda *ks: AK.both(*[S[k] for k in ks])
    OUT["stack_one_each"] = go("one per agent: crowdA seqC day1 m2", st("crowdA", "seqC", "day1", "m2"), save="crowdA + seqC + day1 + m2")
    OUT["stack_one_each_lt"] = go("one per agent + late take", st("crowdA", "seqC", "day1", "m2"), late_take(), save="crowdA + seqC + day1 + m2 + late take")
    OUT["stack_all9"] = go("all nine refusals", st(*S), save="all nine")
    OUT["stack_all9_lt"] = go("all nine + late take", st(*S), late_take(), save="all nine + late take")
    OUT["stack_leaderpull"] = go("no Breakout rules: seqA seqC crowdB m1 m3", st("seqA", "seqC", "crowdB", "m1", "m3"), save="seqA seqC crowdB m1 m3")
    # leave one rule out of the nine, and each rule without its best day
    for k in S: OUT["all9_minus_" + k] = go("all nine minus " + k, st(*[x for x in S if x != k]))
    json.dump(OUT, open(os.path.join(HERE, "rebuild3.json"), "w"), indent=1, default=str)
