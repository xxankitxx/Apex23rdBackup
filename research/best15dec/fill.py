"""15 Dec 2026 (owner): everything about the filler 'spot_pb45 for 60 min after a losing Leader trade, same side' on top of B + G.
Read-only research. Writes fill.json and fillcards/<name>.json.   py -3.13 research/best15dec/fill.py"""
import json, os, random
import numpy as np
import bkit as BK, bverify as V
K, fam, loss, tod = BK.K, BK.fam, BK.loss, BK.tod
HERE = os.path.dirname(os.path.abspath(__file__)); FB = "spot_pb45"
FOUR = BK.CONDUCTORS["four"]


def spec_of(name, book=FB):
    s = BK.CONDUCTORS[name]; return {**s, "extra": list(s["extra"]) + [book]}


def filler(mins=60, side="same", trigger="leader_loss", book=FB, start=0):
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != book:
            return None
        for x in closed:
            if not (float(x["t_out"]) + 60 * start <= trig < float(x["t_out"]) + 60 * mins):
                continue
            if trigger == "leader_loss" and not (loss(x) and fam(x["src"]) == "Leader"): continue
            if trigger == "leader_win" and not ((not loss(x)) and fam(x["src"]) == "Leader"): continue
            if trigger == "any_loss" and not loss(x): continue
            if trigger == "other_loss" and not (loss(x) and fam(x["src"]) != "Leader"): continue
            if side == "same" and x["rr"] != t["rr"]: continue
            if side == "other" and x["rr"] == t["rr"]: continue
            return None
        return "filler outside its window"
    return rule


def windows_rule(wins, book=FB):
    """placebo: the filler is allowed only inside given (day, start, end, side) windows."""
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != book:
            return None
        return None if any(d == day and a <= trig < b and s == t["rr"] for d, a, b, s in wins) else "filler outside its window"
    return rule


def always(day, trig, m, t, closed, ctx):
    return None


base_by, _ = BK.run(FOUR); bg_by, bg_ref = BK.run(FOUR, BK.bg())
PCT = lambda sc: {r["day"]: r["day_pct"] for r in sc["day_by_day"]}
bg_sc = K.evaluate(bg_by); bg_end = bg_sc["all36"]["end_rs"]; bg_pct = PCT(bg_sc)


def one(name, spec, rule, save=False, book=FB):
    by, ref = BK.run(spec, rule); ref = [r for r in ref if "filler outside" not in r["rule"]]
    o, sc = BK.summary(by, ref, base_by); o["vs_bg"] = BK.summary(by, ref, bg_by)[0]["days"]
    ft = [r for r in sc["ledger"] if r["book"] == book]
    o["filler"] = [len(ft), sum(r["ret_pct"] <= 0 for r in ft), sum(r["ret_pct"] >= 20 for r in ft), round(sum(r["ret_pct"] for r in ft) / max(len(ft), 1), 2), len({r["day"] for r in ft})]
    o["x_bg"] = round(o["all36"]["end_rs"] / bg_end, 3); o["worst_day_pct"] = sc["all36"]["worst_day_pct"]
    if save:
        BK.save(os.path.join(HERE, "fillcards"), name, by, name, ref)
    return o, sc, by


OUT = {"bg": BK.summary(bg_by, bg_ref, base_by)[0], "four": BK.summary(base_by, [], base_by)[0]}
BK.save(os.path.join(HERE, "fillcards"), "four", base_by, "today's four"); BK.save(os.path.join(HERE, "fillcards"), "BG", bg_by, "B + G", bg_ref)
main_o, main_sc, main_by = one("fill", spec_of("four"), BK.both(filler(), V.BG), save=True); OUT["fill"] = main_o
print("fill", main_o["all36"], main_o["filler"], flush=True)

# 1. the filler's trades, with what set each one off and what plain B + G did in the same minutes
led = main_sc["ledger"]; bgl = bg_sc["ledger"]; trades = []
for r in led:
    if r["book"] != FB:
        continue
    prev = [x for x in led if x["day"] == r["day"] and x["t_out"] <= r["t_in"] and fam(x["book"]) == "Leader" and x["ret_pct"] <= 0 and x["side"] == r["side"] and r["t_in"] < x["t_out"] + 3600]
    p = prev[-1] if prev else None
    same = [x for x in bgl if x["day"] == r["day"] and x["t_in"] < r["t_out"] and x["t_out"] > r["t_in"]]
    trades.append({**{k: r[k] for k in ("day", "t_in", "t_out", "side", "strike", "entry", "exit", "ret_pct", "lots", "pnl_rs", "money_after")},
                   "trigger": None if not p else {"t_in": p["t_in"], "t_out": p["t_out"], "ret_pct": p["ret_pct"], "min_after": round((r["t_in"] - p["t_out"]) / 60.0, 1)},
                   "bg_same_time": [{k: x[k] for k in ("book", "side", "t_in", "t_out", "ret_pct")} for x in same]})
OUT["trades"] = trades
fp = PCT(main_sc); fac = {d: (1 + fp[d] / 100) / (1 + bg_pct[d] / 100) for d in K.DAYS if abs(fp[d] - bg_pct[d]) > 1e-9}
tot = main_o["all36"]["end_rs"] / bg_end
OUT["day_factors"] = {d: round(f, 3) for d, f in fac.items()}
OUT["without_day"] = {d: round(tot / f, 2) for d, f in fac.items()}
srt = sorted(fac.values(), reverse=True); OUT["without_best_n"] = [round(tot / float(np.prod(srt[:n])), 2) for n in range(0, len(srt) + 1)]

# 2. settings around it
SW = {}
for mn in (15, 30, 40, 45, 50, 55, 60, 65, 70, 75, 90, 120, 180):
    SW["min_%d" % mn] = one("", spec_of("four"), BK.both(filler(mins=mn), V.BG))[0]
for st in (5, 10, 15, 30):
    SW["start_%d" % st] = one("", spec_of("four"), BK.both(filler(start=st), V.BG))[0]
for sd in ("other", "either"):
    SW["side_" + sd] = one("", spec_of("four"), BK.both(filler(side=sd), V.BG))[0]
for tg in ("any_loss", "other_loss", "leader_win"):
    SW["trig_" + tg] = one("", spec_of("four"), BK.both(filler(trigger=tg), V.BG))[0]
SW["always"] = one("", spec_of("four"), V.BG)[0]
SW["noBG"] = one("fill_noBG", spec_of("four"), filler(), save=True)[0]
SW["G_only"] = one("", spec_of("four"), BK.both(filler(), V.G()))[0]
SW["B_only"] = one("", spec_of("four"), BK.both(filler(), V.B()))[0]
thru = lambda rule: (lambda day, trig, m, t, closed, ctx: None if m["book"] == FB else rule(day, trig, m, t, closed, ctx))
SW["thru"] = one("", spec_of("four"), BK.both(filler(), thru(V.G()), V.B()))[0]
OUT["sweep"] = SW; print("sweep done", flush=True)

# 3. other conductors, with their own B + G as the yardstick
OC = {}
for c in ("c9s", "cxe", "clock", "ts_three", "c9s_three", "ts_fade"):
    b0, r0 = BK.run(BK.CONDUCTORS[c], BK.bg()); s0 = BK.summary(b0, r0, base_by)[0]
    o = one("", spec_of(c), BK.both(filler(), BK.bg()))[0]
    OC[c] = {"bg": s0, "fill": o, "x": round(o["all36"]["end_rs"] / s0["all36"]["end_rs"], 2)}
OUT["other"] = OC; print("other done", flush=True)

# 4. other books in the same window (how special is spot_pb45?)
OB = {}
for b in ("spot_pb30", "spot_pb60", "spot_pb", "apex_pb", "spot_orb30", "spot_orb60", "fade3x", "thr_hw", "t28_fwd", "p02_clock", "c20_9s", "fx_c20_9y"):
    if b in K.BOOKS:
        OB[b] = one("", spec_of("four", b), BK.both(filler(book=b), V.BG), book=b)[0]
OUT["other_books"] = OB
ALLB = {}
for b in K.BOOKS:
    if b in FOUR["others"] or b == "ts_c20_9y":
        continue
    o = one("", spec_of("four", b), BK.both(filler(book=b), V.BG), book=b)[0]
    ALLB[b] = [o["all36"]["end_rs"], o["all36"]["lost"], o["all36"]["trades"], o["filler"], o["live10"]["end_rs"], o["first18"]["end_rs"], o["last18"]["end_rs"]]
OUT["all_books"] = ALLB; print("books done", flush=True)

# 5. the book's own paper record, inside and outside the window
D = BK.C.load(); ins, outs = [], []
for d in K.DAYS:
    ll = [x for x in bg_by[d] if loss(x) and fam(x["src"]) == "Leader"]
    for t in D[d]["books"].get(FB, []):
        r = 100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0)
        (ins if any(float(x["t_out"]) <= float(t["t_in"]) < float(x["t_out"]) + 3600 and x["rr"] == t["rr"] for x in ll) else outs).append(r)
st = lambda a: [len(a), sum(x <= 0 for x in a), round(float(np.mean(a)), 2) if a else 0.0, sum(x >= 20 for x in a)]
OUT["paper"] = {"inside": st(ins), "outside": st(outs)}

# 6. coin toss: the same number of windows on the same days and sides, each 60 minutes, at random times
real = []
for d in K.DAYS:
    for x in main_by[d]:
        if loss(x) and fam(x["src"]) == "Leader":
            real.append((d, float(x["t_out"]), float(x["t_out"]) + 3600, x["rr"]))
OUT["windows"] = len(real); rnd = random.Random(15122026); PL = []
for i in range(100):
    wins = []
    for d, a, b, s in real:
        t0 = BK.R.fl(d)["t_open"]; a2 = t0 + rnd.uniform(5 * 60, 345 * 60); wins.append((d, a2, a2 + 3600, s))
    o = one("", spec_of("four"), BK.both(windows_rule(wins), V.BG))[0]
    PL.append([o["x_bg"], o["all36"]["lost"], o["all36"]["trades"], o["filler"][0], o["filler"][1], o["live10"]["end_rs"]])
    if i % 20 == 19:
        print("placebo", i + 1, flush=True)
OUT["placebo"] = PL
json.dump(OUT, open(os.path.join(HERE, "fill.json"), "w"), indent=1, default=str)
xs = sorted(p[0] for p in PL); print("placebo x median", xs[50], "max", xs[-1], "real", main_o["x_bg"], "paper", OUT["paper"])
