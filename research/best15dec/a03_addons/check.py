"""Neighbours, stacks, placebos and other conductors for the add-ons that helped alone. Resumable: run until it prints 'done N of N'."""
import json, sys, time, zlib
import addons as A
from a3c import *
t0 = time.time()
V, rest, both = A.V, A.rest, BK.both

def or_margin(pts):
    def rule(day, trig, m, t, closed, ctx):
        if NAME[m["book"]] != "OpenRange": return None
        p, o = fut(day, trig); d = (p - o) if t["rr"] == "CE" else (o - p)
        if d < pts: return "A: OpenRange needs the index %g pts on its side of the open" % pts
    return rule
def rand_refuse(who, p, seed):
    def rule(day, trig, m, t, closed, ctx):
        if NAME[m["book"]] == who and (zlib.crc32(("%d|%s|%d" % (seed, day, round(float(t["t_in"])))).encode()) % 10000) < p * 10000:
            return "A: placebo random %s" % who
    return rule
def rest_after_win(who, mins):
    def rule(day, trig, m, t, closed, ctx):
        if NAME[m["book"]] != who: return None
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * mins: break
            if not loss(x) and x["rr"] == t["rr"] and NAME[x["src"]] != who: return "A: placebo %s rests after another book's WIN on that side" % who
    return rule

Q = {}   # name -> (conductor, rule)
LA = lambda n, side="same": rest("Leader", "any", n, side)
for n in (40, 50, 75, 90): Q[f"n_lead_after_any_{n}"] = ("four", LA(n))
for n in (30, 45, 60): Q[f"n_lead_after_any_{n}_anyside"] = ("four", LA(n, "any"))
for n in (30, 45, 60): Q[f"n_lead_after_nonlead_{n}"] = ("four", both(*[rest("Leader", a, n) for a in A.FAMS[1:]]))
for p in (-30, -15, -5, 5, 15, 30): Q[f"n_or_margin_{p}"] = ("four", or_margin(p))
for h in (10.5, 11, 12, 12.5, 13.5, 14): Q[f"n_brk_from_{h}"] = ("four", A.hours("Breakout", 0, h))
Q["n_brk_not_9"] = ("four", A.hours("Breakout", 0, 10)); Q["n_brk_not_10_12"] = ("four", A.hours("Breakout", 10, 12)); Q["n_brk_not_11_13"] = ("four", A.hours("Breakout", 11, 13))
# stacks (each part helped alone)
S = {"L45": LA(45), "ORopen": V["cl_or_with_open"], "BRK13": V["cl_brk_not_before_13"], "BRK1013": V["cl_brk_not_10_13"], "CAP5": V["cl_cap_5"], "BRKpull60": V["brk_after_pull_60"],
     "PULL11": V["cl_pull_not_11"], "L30": LA(30)}
STACKS = [("L45", "ORopen"), ("L45", "BRK13"), ("ORopen", "BRK13"), ("L45", "ORopen", "BRK13"), ("L45", "CAP5"), ("ORopen", "CAP5"), ("L45", "ORopen", "CAP5"),
          ("L45", "BRKpull60"), ("L45", "ORopen", "BRKpull60"), ("L45", "ORopen", "BRK1013"), ("L45", "ORopen", "BRK13", "CAP5"), ("L30", "ORopen"), ("L45", "ORopen", "PULL11")]
for st in STACKS: Q["s_" + "+".join(st)] = ("four", both(*[S[x] for x in st]))
# other conductors: plain B + G, then with the add-on
for c in ("c9s", "cxe", "clock", "ts_three", "c9s_three"):
    Q[f"o_{c}_BG"] = (c, None)
    for k in ("L45", "ORopen", "BRK13", "CAP5"): 
        if not (k == "BRK13" and c.endswith("three")): Q[f"o_{c}_{k}"] = (c, S[k])
    Q[f"o_{c}_L45+ORopen"] = (c, both(S["L45"], S["ORopen"]))
# placebos
Q["p_lead_rests_45_after_other_books_WIN"] = ("four", rest_after_win("Leader", 45))
Q["p_lead_rests_45_after_loss_OTHER_side"] = ("four", rest("Leader", "any", 45, "other"))
for s in range(20): Q[f"p_rand_leader_9of105_{s:02d}"] = ("four", rand_refuse("Leader", 9 / 105.0, s))
for s in range(20): Q[f"p_rand_or_6of29_{s:02d}"] = ("four", rand_refuse("OpenRange", 6 / 29.0, s))
for s in range(20): Q[f"p_rand_brk_43of49_{s:02d}"] = ("four", rand_refuse("Breakout", 43 / 49.0, s))

if __name__ == "__main__":
    P = os.path.join(HERE, "checks.json"); out = json.load(open(P)) if os.path.exists(P) else {}
    base_by, _ = BK.run(A.FOUR)
    for nm, (c, rule) in Q.items():
        if nm in out: continue
        if time.time() - t0 > 70: break
        json.dump(out, open(P, "w"), indent=1)
        by, ref = BK.run(BK.CONDUCTORS[c], both(BK.bg(), rule) if rule else BK.bg()); s, _ = A.score(by, ref, base_by); out[nm] = s
        print(line(nm, s, "ref " + str(s["addon_refused"])), flush=True)
    json.dump(out, open(P, "w"), indent=1); print("done", len(out), "of", len(Q), "elapsed", round(time.time() - t0))
