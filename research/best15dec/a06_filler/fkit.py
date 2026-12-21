"""a06: FIXED filler books under filter B + rule G on today's four. Read-only study.
A filler is an 'extra' book of the conductor spec plus a rule that refuses it outside its window.
modes (any mix of letters):  a = while the Leader rests under G part 1 (a_side: same = only the side that lost / other / any)
                             b = while every book rests under G part 2 (the filler alone is let through)
                             c = within c_min minutes after filter B refused the Leader (c_side: same / any)
                             'always' = no window: the filler is simply a fifth book under B + G
placebo: windows={day: [(start, end, side|None)]} -> the filler is allowed only inside those given spans."""
import os, sys, random
os.environ.setdefault("APEX_PORT", "9006")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import bkit as BK
K, fam, loss = BK.K, BK.fam, BK.loss
FOUR = ["ts_c20_9y"] + BK.REST
OUTSIDE = [b for b in K.BOOKS if b not in FOUR]
SPECS = BK.CONDUCTORS
BREF = {}          # day -> [(time, side)] of filter B refusals in the latest run


def spec_with(filler, base="four"):
    s = dict(SPECS[base]); s["extra"] = list(s["extra"]) + ([filler] if filler else []); return s


def frule(filler, mode="a", a_side="same", c_min=30, c_side="any", lead_rest=60, fam2_rest=30, thr=BK.THR, windows=None, a_min=None, exempt2=None):
    a_len = 60.0 * (a_min or lead_rest)
    ex2 = ("b" in mode and mode != "always") if exempt2 is None else exempt2

    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]; st = ctx["state"]; side = t["rr"]
        part2 = bool(fam2_rest and len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) and fam(closed[-1]["src"]) == fam(closed[-2]["src"])
                     and trig < float(closed[-1]["t_out"]) + 60.0 * fam2_rest)
        rest_sides = set(); fill_sides = set()
        for x in reversed(closed):
            age = trig - float(x["t_out"])
            if age >= max(60.0 * lead_rest, a_len):
                break
            if loss(x) and fam(x["src"]) == "Leader" and x["src"] != filler:
                if age < 60.0 * lead_rest:
                    rest_sides.add(x["rr"])
                if age < a_len:
                    fill_sides.add(x["rr"])
        if b != filler or mode == "always":
            if part2:
                return "G: a family lost twice running, all rest"
            if fam(b) == "Leader":
                for x in reversed(closed):
                    if trig >= float(x["t_out"]) + 60.0 * lead_rest:
                        break
                    if loss(x) and fam(x["src"]) == "Leader" and x["rr"] == side:
                        return "G: Leader rests on the side that lost"
            if b == ctx["lead"]:
                f = ctx["feat"]
                if f and np.isfinite(f["iv"]) and f["iv"] < thr:
                    st.setdefault("bref", []).append((float(trig), side)); BREF.setdefault(day, []).append((float(trig), side))
                    return "B: iv under %.2f" % thr
            return None
        # the filler, windowed
        if windows is not None:
            ok = any(s <= trig < e and (sd is None or sd == side) for s, e, sd in windows.get(day, ()))
        else:
            ok = False
            if "a" in mode and fill_sides:
                ok = ok or (a_side == "any") or (a_side == "same" and side in fill_sides) or (a_side == "other" and side not in fill_sides)
            if "b" in mode and part2:
                ok = True
            if "c" in mode:
                for tt, sd in st.get("bref", ()):
                    if 0 <= trig - tt < 60.0 * c_min and (c_side == "any" or sd == side):
                        ok = True
        if not ok:
            return "filler: outside its window"
        if part2 and not ex2:
            return "filler: all rest"
        return None
    return rule


_BG = {}


def bg_base(base="four"):
    """plain B + G on this conductor, its refusals, its B refusal times and the spans of each kind per day (cached)."""
    if base not in _BG:
        BREF.clear(); by, ref = BK.run(SPECS[base], frule(None)); br = {d: list(v) for d, v in BREF.items()}
        wa = windows_of(by, "a"); wb = windows_of(by, "b")
        _BG[base] = (by, ref, br, {"a": set(wa), "b": set(wb), "c": set(br)})
    return _BG[base]


def run(filler, base="four", **kw):
    """Days on which no window of the asked kind opens under plain B + G are identical to plain B + G (nothing differs before the
    first window), so only the other days are simulated; 'always' and placebos simulate every day."""
    md = kw.get("mode", "a"); by0, ref0, br0, has = bg_base(base)
    if md == "always":
        days = list(K.DAYS)
    elif kw.get("windows") is not None:
        days = [d for d in K.DAYS if d in kw["windows"]]
    else:
        days = [d for d in K.DAYS if any(d in has[c] for c in md)]
    BREF.clear(); by1, ref1 = BK.run(spec_with(filler, base), frule(filler, **kw), days=days) if days else ({}, [])
    for d in K.DAYS:
        if d not in by1:
            BREF[d] = list(br0.get(d, ()))
    by = {d: by1.get(d, by0[d]) for d in K.DAYS}; ref = sorted(ref1 + [r for r in ref0 if r["day"] not in by1], key=lambda r: (r["day"], r["time"]))
    return by, [r for r in ref if not r["rule"].startswith("filler")], ref


def fstats(by, filler, days=None):
    ft = [(d, 100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0)) for d in (days or K.DAYS) for t in by[d] if t["src"] == filler]
    x = [r for _, r in ft]
    return {"trades": len(x), "lost": sum(r <= 0 for r in x), "big_wins_20pct": sum(r >= 20 for r in x), "big_losses_20pct": sum(r <= -20 for r in x), "sum_pct": round(sum(x), 1), "days": len({d for d, _ in ft})}


def brief(by, ref, filler, base_by=None):
    o, sc = BK.summary(by, ref, base_by)
    r = {k: {"end_rs": o[k]["end_rs"], "trades": o[k]["trades"], "lost": o[k]["lost"], "fall": o[k]["deepest_fall_pct"]} for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}
    r["refused"] = o["refused"]
    if "days" in o:
        r["days"] = o["days"]
    for nm, dl in (("all36", K.DAYS), ("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
        r["fill_" + nm] = fstats(by, filler, dl)
    return r


def windows_of(by, mode, a_side="same", c_min=30, c_side="any", lead_rest=60, fam2_rest=30, a_min=None, filler=None, full_ref=None):
    """the spans the filler was allowed in, read back from a finished run (for the placebo)."""
    W = {}
    for d in K.DAYS:
        tr = sorted(by[d], key=lambda x: float(x["t_out"])); w = []
        if "a" in mode:
            for x in tr:
                if loss(x) and fam(x["src"]) == "Leader" and x["src"] != filler:
                    sd = {"same": x["rr"], "any": None, "other": ("PE" if x["rr"] == "CE" else "CE")}[a_side]
                    w.append((float(x["t_out"]), float(x["t_out"]) + 60.0 * (a_min or lead_rest), sd))
        if "b" in mode:
            for i in range(1, len(tr)):
                if loss(tr[i]) and loss(tr[i - 1]) and fam(tr[i]["src"]) == fam(tr[i - 1]["src"]):
                    w.append((float(tr[i]["t_out"]), float(tr[i]["t_out"]) + 60.0 * fam2_rest, None))
        if "c" in mode:
            for tt, sd in sorted(set(BREF.get(d, ()))):
                w.append((tt, tt + 60.0 * c_min, None if c_side == "any" else sd))
        if w:
            W[d] = w
    return W


def shuffle_windows(W, seed):
    """same days, same lengths and sides, random start between 09:20 and 15:25 (clipped lengths kept inside the session)."""
    rnd = random.Random(seed); out = {}
    for d, ws in W.items():
        day0 = min(s for s, _, _ in ws); base = day0 - ((day0 + 19800) % 86400)      # midnight IST of that day (epoch)
        lo, hi = base + 9 * 3600 + 20 * 60, base + 15 * 3600 + 25 * 60; o = []
        for s, e, sd in ws:
            ln = min(e, hi) - max(s, lo)
            if ln <= 0:
                continue
            s2 = rnd.uniform(lo, hi - ln); o.append((s2, s2 + ln, sd))
        out[d] = o
    return out


# ---------- several fillers at once, other conductors, placebo ----------
def mrule(fillers, lead_rest=60, fam2_rest=30, thr=BK.THR):
    """fillers = {book: dict(mode=, a_side=, a_min=, c_min=, c_side=, windows=)}; same meaning as frule, each book with its own window."""
    FS = set(fillers)

    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]; st = ctx["state"]; side = t["rr"]; cfg = fillers.get(b); md = cfg.get("mode", "a") if cfg else None
        part2 = bool(fam2_rest and len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) and fam(closed[-1]["src"]) == fam(closed[-2]["src"])
                     and trig < float(closed[-1]["t_out"]) + 60.0 * fam2_rest)
        if cfg is None or md == "always":
            if part2:
                return "G: a family lost twice running, all rest"
            if fam(b) == "Leader":
                for x in reversed(closed):
                    if trig >= float(x["t_out"]) + 60.0 * lead_rest:
                        break
                    if loss(x) and fam(x["src"]) == "Leader" and x["rr"] == side:
                        return "G: Leader rests on the side that lost"
            if b == ctx["lead"]:
                f = ctx["feat"]
                if f and np.isfinite(f["iv"]) and f["iv"] < thr:
                    st.setdefault("bref", []).append((float(trig), side)); BREF.setdefault(day, []).append((float(trig), side))
                    return "B: iv under %.2f" % thr
            return None
        if cfg.get("windows") is not None:
            ok = any(s <= trig < e and (sd is None or sd == side) for s, e, sd in cfg["windows"].get(day, ()))
        else:
            ok = False; a_len = 60.0 * (cfg.get("a_min") or lead_rest); a_side = cfg.get("a_side", "same")
            if "a" in md:
                fs = set()
                for x in reversed(closed):
                    if trig - float(x["t_out"]) >= a_len:
                        break
                    if loss(x) and fam(x["src"]) == "Leader" and x["src"] not in FS:
                        fs.add(x["rr"])
                if fs:
                    ok = (a_side == "any") or (a_side == "same" and side in fs) or (a_side == "other" and side not in fs)
            if "b" in md and part2:
                ok = True
            if "c" in md:
                for tt, sd in st.get("bref", ()):
                    if 0 <= trig - tt < 60.0 * cfg.get("c_min", 30) and (cfg.get("c_side", "any") == "any" or sd == side):
                        ok = True
        if not ok:
            return "filler: outside its window"
        if part2 and "b" not in md and not cfg.get("exempt2"):
            return "filler: all rest"
        return None
    return rule


def mrun(fillers, base="four", lead_rest=60, fam2_rest=30, thr=BK.THR):
    s = dict(SPECS[base]); s["extra"] = list(s["extra"]) + [b for b in fillers if b not in s["extra"]]
    BREF.clear(); by, ref = BK.run(s, mrule(fillers, lead_rest, fam2_rest, thr))
    return by, [r for r in ref if not r["rule"].startswith("filler")], ref


def mbrief(by, ref, fillers, base_by):
    o, sc = BK.summary(by, ref, base_by)
    r = {k: {"end_rs": o[k]["end_rs"], "trades": o[k]["trades"], "lost": o[k]["lost"], "fall": o[k]["deepest_fall_pct"]} for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}
    r["refused_losers_small_big"] = o["refused"]; r["days_better_worse_same_vs_four"] = o["days"]
    for nm, dl in (("all36", K.DAYS), ("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
        r["fill_" + nm] = {b: fstats(by, b, dl) for b in fillers}
    return r


def ftrades(by, books):
    import time as _t
    return [{"day": d, "time": _t.strftime("%H:%M", _t.gmtime(float(t["t_in"]) + 19800)), "out": _t.strftime("%H:%M", _t.gmtime(float(t["t_out"]) + 19800)), "book": t["src"], "side": t["rr"],
             "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "reason": t.get("reason")} for d in K.DAYS for t in by[d] if t["src"] in books]


def days_vs(by, other_by):
    """days better / worse than another account, only on days whose trades differ"""
    key = lambda x: (x.get("src"), round(float(x["t_in"]))); a, b = K.evaluate(by), K.evaluate(other_by)
    p = {r["day"]: r["day_pct"] for r in a["day_by_day"]}; q = {r["day"]: r["day_pct"] for r in b["day_by_day"]}
    ch = [d for d in K.DAYS if {key(x) for x in by[d]} != {key(x) for x in other_by[d]}]
    return [sum(p[d] > q[d] for d in ch), sum(p[d] < q[d] for d in ch), 36 - len(ch)]
