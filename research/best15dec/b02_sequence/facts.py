"""Facts about the account's own day so far for each candidate trade, known at the signal second (closed trades only)."""
import os, sys
os.environ["APEX_PORT"] = "9012"
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK
NM = {"ts_c20_9y": "L", "spot_orb45": "O", "apex_edge": "P", "noise_brk": "B", "spot_pb45": "F"}
tod = AK.tod
def ret(x): return 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)
def facts(trig, book, t, closed):
    """closed = finished account trades today; t = candidate (only rr, strike, entry, t_in read)."""
    f = {}; b = NM.get(book, book); f["book"] = b; f["side"] = t["rr"]; f["hr"] = tod(trig)
    f["n_day"] = len(closed) + 1
    own = [x for x in closed if x["src"] == book]; f["n_book"] = len(own) + 1
    ss = [x for x in closed if x["rr"] == t["rr"]]; f["n_side"] = len(ss) + 1
    f["wins"] = sum(not AK.loss(x) for x in closed); f["losses"] = sum(AK.loss(x) for x in closed)
    m = 1.0
    for x in closed: m *= 1.0 + ret(x) / 100.0
    f["day_pct"] = 100.0 * (m - 1.0)
    pk = 1.0; mm = 1.0
    for x in closed:
        mm *= 1.0 + ret(x) / 100.0; pk = max(pk, mm)
    f["from_peak"] = 100.0 * (mm / pk - 1.0)
    if closed:
        p = closed[-1]; f["p_book"] = NM.get(p["src"], p["src"]); f["p_side"] = p["rr"]; f["p_win"] = not AK.loss(p); f["p_ret"] = ret(p)
        f["gap"] = (trig - float(p["t_out"])) / 60.0; f["flip"] = p["rr"] != t["rr"]; f["p_same_strike"] = (p["rr"] == t["rr"] and p["strike"] == t["strike"])
        f["p_hold"] = (float(p["t_out"]) - float(p["t_in"])) / 60.0
        k = 0
        for x in reversed(closed):
            if AK.loss(x) == AK.loss(p): k += 1
            else: break
        f["streak"] = k if f["p_win"] else -k
    else:
        f.update(p_book="-", p_side="-", p_win=None, p_ret=None, gap=None, flip=None, p_same_strike=None, p_hold=None, streak=0)
    if ss:
        q = ss[-1]; f["s_win"] = not AK.loss(q); f["s_ret"] = ret(q); f["s_gap"] = (trig - float(q["t_out"])) / 60.0
        f["s_same_strike"] = q["strike"] == t["strike"]
        f["s_vs_exit"] = 100.0 * (float(t["entry"]) / float(q["exit"]) - 1.0) if q["strike"] == t["strike"] else None
        f["s_vs_entry"] = 100.0 * (float(t["entry"]) / float(q["entry"]) - 1.0) if q["strike"] == t["strike"] else None
        f["s_strike_move"] = (t["strike"] - q["strike"]) * (1 if t["rr"] == "CE" else -1)
        f["s_book"] = NM.get(q["src"], q["src"])
    else:
        f.update(s_win=None, s_ret=None, s_gap=None, s_same_strike=None, s_vs_exit=None, s_vs_entry=None, s_strike_move=None, s_book="-")
    if own:
        q = own[-1]; f["o_win"] = not AK.loss(q); f["o_ret"] = ret(q); f["o_gap"] = (trig - float(q["t_out"])) / 60.0; f["o_flip"] = q["rr"] != t["rr"]
        f["o_prem"] = 100.0 * (float(t["entry"]) / float(q["entry"]) - 1.0) if (q["rr"] == t["rr"] and q["strike"] == t["strike"]) else None
        f["o_wins"] = sum(not AK.loss(x) for x in own); f["o_losses"] = len(own) - f["o_wins"]
    else:
        f.update(o_win=None, o_ret=None, o_gap=None, o_flip=None, o_prem=None, o_wins=0, o_losses=0)
    os_ = [x for x in ss if x["src"] == book]; f["n_book_side"] = len(os_) + 1
    f["ever_same_strike"] = any(x["strike"] == t["strike"] and x["rr"] == t["rr"] for x in closed)
    return f
def table():
    A = AK.alpha(); rows = []
    for d in AK.K.DAYS:
        tr = sorted(A["by"][d], key=lambda x: x["t_in"])
        for i, t in enumerate(tr):
            trig = float(t.get("trigger_t") or t["t_in"])
            closed = [x for x in tr[:i] if float(x["t_out"]) <= trig]
            f = facts(trig, t["src"], t, closed); f["day"] = d; f["ret"] = ret(t); f["cls"] = "L" if AK.loss(t) else ("W" if f["ret"] < 20 else "G")
            f["open_closed_gap"] = len(tr[:i]) - len(closed)
            rows.append(f)
    return rows
