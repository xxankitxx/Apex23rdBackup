"""15 Dec 2026: my own rebuilds, from the agents' words, of the rules they put forward on conductor_alpha. Read-only. -> rebuild2.json"""
import json, os, sys
import numpy as np
import akit as AK
K = AK.K; HERE = os.path.dirname(os.path.abspath(__file__)); FIVE = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")
sec = lambda t: (float(t) + 19800) % 86400
win = lambda x: float(x["exit"]) > float(x["entry"])
ALLD = list(K.DAYS) + AK.NEW

def s2_A(hh=14.0):                       # Leader takes no put from 14:00
    def r(day, trig, m, t, closed, ctx):
        return "Leader put from 14:00" if AK.fam(m["book"]) == "Leader" and t["rr"] == "PE" and sec(trig) >= hh * 3600 else None
    return r

def s2_B(gap=0.0):                       # Breakout: no re-entry in the same contract below the last sale price
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "noise_brk": return None
        same = [x for x in closed if x["rr"] == t["rr"] and float(x.get("strike", -1)) == float(t["strike"])]
        return "Breakout cheaper re-entry" if same and float(t["entry"]) < float(same[-1]["exit"]) * (1 - gap) else None
    return r

def s2_C(a=50, b=90):                    # nobody enters 50-90 min after the account's last trade closed, if it won
    def r(day, trig, m, t, closed, ctx):
        if not closed: return None
        x = max(closed, key=lambda c: float(c["t_out"])); d = (trig - float(x["t_out"])) / 60.0
        return "stale after a win" if win(x) and a <= d < b else None
    return r

_RNG = {}
def rng(day):
    if day not in _RNG:
        a = np.asarray(AK.tape(day)["fmid"], float); _RNG[day] = (float(np.nanmax(a) - np.nanmin(a)), float(np.nanmax(a[:1800]) - np.nanmin(a[:1800])))
    return _RNG[day]

def d5_1(frac=0.5):                      # Breakout off from 09:45 when the first 30 min range is under half the 5-day average day range
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "noise_brk" or sec(trig) < 9.75 * 3600: return None
        i = ALLD.index(day); prev = ALLD[max(0, i - 5):i]
        if not prev: return None
        return "quiet start" if rng(day)[1] < frac * float(np.mean([rng(d)[0] for d in prev])) else None
    return r

def c3_A(line=2 / 3, look=60, least=10, excl="five"):    # Leader and Breakout refused when other books' same-side trades finished in the last hour mostly won
    def r(day, trig, m, t, closed, ctx):
        if AK.fam(m["book"]) != "Leader" and m["book"] != "noise_brk": return None
        w = n = 0
        for b, tr in ctx["all"].items():
            if b == m["book"] or (excl == "five" and b in FIVE): continue
            for x in tr:
                if x["rr"] == t["rr"] and x.get("t_out") and trig - 60 * look <= float(x["t_out"]) <= trig: n += 1; w += float(x["exit"]) > float(x["entry"])
        return "crowd already paid" if n >= least and w / n >= line else None
    return r

def c3_B(n0=22, look=15, excl="five"):   # Pullback refused when 22+ same-side trades of other books finished at a loss in the last 15 min
    def r(day, trig, m, t, closed, ctx):
        if m["book"] != "apex_edge": return None
        n = sum(1 for b, tr in ctx["all"].items() if b != m["book"] and not (excl == "five" and b in FIVE) for x in tr
                if x["rr"] == t["rr"] and x.get("t_out") and trig - 60 * look <= float(x["t_out"]) <= trig and float(x["exit"]) <= float(x["entry"]))
        return "crowd losing" if n >= n0 else None
    return r

RULES = {"seq_A leader no put from 14:00": s2_A(), "seq_B breakout no cheaper re-entry": s2_B(), "seq_C 50-90 min after a win": s2_C(),
         "seq_A+B": AK.both(s2_A(), s2_B()), "seq_A+B+C": AK.both(s2_A(), s2_B(), s2_C()),
         "day_1 quiet start": d5_1(), "crowd_A (others = not alpha's five)": c3_A(), "crowd_A (others = every other book)": c3_A(excl="self"),
         "crowd_B (not five)": c3_B(), "crowd_B (every other)": c3_B(excl="self")}
if __name__ == "__main__":
    OUT = {}
    for n, r in RULES.items():
        by, ref = AK.run(extra=r); o = AK.score(by, ref); t2 = AK.two(extra=r); OUT[n] = {"score": o, "two": {k: t2[k] for k in ("end_rs", "trades", "lost")}}
        print(AK.line(n[:34], o, t2), "Rs cr", round(o["all36"]["end_rs"] / 1e7), flush=True)
    json.dump(OUT, open(os.path.join(HERE, "rebuild2.json"), "w"), indent=1, default=str)
