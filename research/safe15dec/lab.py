"""15 Dec 2026 (owner): three safety rules, tested on every book and every conductor account on the 36 taped days.
Read-only on the trade table and apex.fastlab's second-by-second option prices. Nothing in the system is changed.
    set APEX_PORT=8979 ; py -3.13 research/safe15dec/lab.py        -> result.json (+ live_<scenario>.json)

RULE 1  profit ladder: once the option's bid is +10 % over the entry the stop is +5 %; at +15 % it is +10 %; and so on in
        steps of 5. Sold at the bid of the second the bid is at or under the stop. After a ladder exit, for 30 minutes,
        the NEXT trade may not be on the other side until that option's bid has fallen back to its entry price.
        1b (other reading): the stop trails 5 % of the price under the highest bid, once +10 % was seen.
RULE 2  after a trade booked with a profit, no new trade on the same side for 15 minutes.
        2b: unless the new signal is stronger: its strength score S is higher than the last one's AND the future has moved
        further that way (higher for a call, lower for a put) than at the last one's signal.
RULE 3  after a losing trade the book and its family give no trade for 60 minutes. 3b: only on the side that lost.
X1      the ladder starts one step earlier: at +5 % the stop is the entry price.
X2      after two losing trades in a row (any books) no new trade for 30 minutes.
X3      once +10 % was seen the stop is the entry price and stays there (a winner cannot turn into a loser)."""
import copy, json, os, sys, time
import numpy as np
os.environ.setdefault("APEX_PORT", "8979")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "choose15dec"))
import kit as K
from apex import config, fastlab as FL
from apex.engine import conductor as cond
C, AS, SR = K.C, K.SR.AS, K.SR
TODAY = "2026-12-15"
_fl = {}


def fl(day):
    if day not in _fl:
        _fl[day] = FL.load_day(day)
    return _fl[day]


_bp = {}


def _full(day, strike, rr):
    """the whole day's bid of one option, the last live bid carried forward; None when the strike is not on the tape."""
    k = (day, float(strike), rr)
    if k not in _bp:
        D = fl(day); Ks = D["K"].astype(float); j = int(np.argmin(np.abs(Ks - float(strike)))); out = None
        if abs(Ks[j] - float(strike)) <= 0.5:
            b = D["opt"][:, j, 0 if rr == "CE" else 1, 0].astype(float); ok = np.isfinite(b) & (b > 0)
            if ok.sum() >= 5:
                idx = np.where(ok, np.arange(len(b)), 0); np.maximum.accumulate(idx, out=idx); b = b[idx]
                first = int(np.argmax(ok)); b[:first] = b[first]; out = b
        _bp[k] = out
    return _bp[k]


def bidpath(day, t):
    """the option's bid from the entry second to the close, or None."""
    D = fl(day)
    if str(t.get("expiry") or D["expiry"]) != str(D["expiry"]):
        return None
    full = _full(day, t["strike"], t["rr"])
    r0 = int(round(float(t["t_in"]) - D["t_open"]))
    if full is None or r0 < 0 or r0 >= FL.N - 2:
        return None
    b = full[r0:]
    if abs(b[0] / float(t["entry"]) - 1.0) > 0.08:   # the recorded price and the tape disagree at the entry second: leave the trade alone
        return None
    return b


def ladder(day, t, mode):
    """the trade with the ladder exit applied (a copy), or the trade itself. mode: 'step' (rule 1), 'pct' (1b), 'be' (X1 + rule 1)."""
    b = bidpath(day, t)
    if b is None:
        return t, "nopath"
    e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"])))
    if n < 2:
        return t, "short"
    seg = b[1:n]                                   # seconds after the entry, before the book's own exit second
    if not len(seg):
        return t, "short"
    peak = np.maximum.accumulate(seg); gain = 100.0 * (peak / e - 1.0)
    if mode == "pct":
        stop = np.where(gain >= 10.0, peak * 0.95, -1.0)
    elif mode == "be10":
        stop = np.where(gain >= 10.0, e, -1.0)
    else:
        lvl = np.floor((gain + 1e-9) / 5.0) * 5.0
        stop = np.where(lvl >= (5.0 if mode == "be" else 10.0), e * (1.0 + (lvl - 5.0) / 100.0), -1.0)
    hit = np.nonzero(seg <= stop)[0]
    if not len(hit):
        return t, "kept"
    s = int(hit[0]) + 1; x = float(seg[hit[0]]); t2 = dict(t)
    to = float(t["t_in"]) + s
    t2.update(exit=x, t_out=to, _out=to, ret_pct=round(100.0 * (x / e - 1.0), 3), reason="LADDER", _tsl=True, _own_exit=float(t["exit"]), _own_out=float(t["t_out"]),
              time_out=time.strftime("%H:%M:%S", time.gmtime(to + 19800)))
    if t2.get("pnl_rs") is not None and t.get("qty"):
        t2["pnl_rs"] = round((x - e) * float(t["qty"]), 2)
    return t2, "ladder"


def fam(b):
    if "c20_9" in b: return "Leader"
    if b == "apex_edge" or b.startswith("edge_"): return "Pullback"
    if b.startswith("spot_orb"): return "Opening range"
    if b.startswith("fade") or b.startswith("orbfade"): return "Fade"
    if b.startswith(("p02_", "p05_")): return "Forecast"
    if b.startswith("t28_"): return "t28"
    if "_ctl" in b: return "Control"
    return b                                        # every other book is its own family


def fell_back(day, x, now):
    """has the ladder-exited option's bid been at or under its entry price between its exit and `now`?"""
    b = bidpath(day, x)
    if b is None:
        return True
    a = int(round(float(x["t_out"]) - float(x["t_in"]))); z = int(round(float(now) - float(x["t_in"])))
    seg = b[a:max(a + 1, z + 1)]
    return bool(len(seg) and seg.min() <= float(x["entry"]))


def rules_admit(day, on, info):
    """the extra yes/no on top of an account's own rules. on: set of rule names. info: {(src, t_in): source trade}."""
    def admit(trig, m, t, closed):
        if not closed:
            return None
        bk = m["book"] if isinstance(m, dict) else m; side = t["rr"]; last = closed[-1]
        if "1after" in on:
            src = info.get((last["src"], last["t_in"])) or {}
            if src.get("_tsl") and last["rr"] != side and trig < float(last["t_out"]) + 1800.0 and not fell_back(day, dict(src, t_out=last["t_out"]), trig):
                return "rule 1: other side within 30 min of a ladder exit, the option has not come back to its entry"
        if "2a" in on or "2b" in on:
            for x in reversed(closed):
                if trig >= float(x["t_out"]) + 900.0:
                    break
                if x["rr"] == side and (x.get("pnl_rs") or 0) > 0:
                    if "2b" in on:
                        o = (info.get((x["src"], x["t_in"])) or {}).get("signal_trig") or {}; n = t.get("signal_trig") or {}
                        try:
                            stronger = float(n["S"]) > float(o["S"]) and (float(n["fut_mid"]) - float(o["fut_mid"])) * (1 if side == "CE" else -1) > 0
                        except (KeyError, TypeError, ValueError):
                            stronger = False
                        if stronger:
                            break
                    return "rule 2: same side within 15 min of a booked profit"
        if "3a" in on or "3b" in on:
            f = fam(bk)
            for x in reversed(closed):
                if trig >= float(x["t_out"]) + 3600.0:
                    break
                if (x.get("pnl_rs") or 0) <= 0 and fam(x["src"]) == f and ("3a" in on or x["rr"] == side):
                    return "rule 3: the family lost within 60 min"
        if "x2" in on and len(closed) >= 2 and (closed[-1].get("pnl_rs") or 0) <= 0 and (closed[-2].get("pnl_rs") or 0) <= 0 and trig < float(last["t_out"]) + 1800.0:
            return "X2: two losses in a row, 30 min"
        return None
    return admit


SCEN = [  # name, ladder mode, admission rules, plain words
    ("base", None, (), "As it is today"),
    ("R1", "step", ("1after",), "Rule 1: ladder stop + no other side for 30 min"),
    ("R1_exit_only", "step", (), "Rule 1, the ladder stop alone"),
    ("R1b", "pct", ("1after",), "Rule 1, other reading: stop 5 % under the highest price"),
    ("R2", None, ("2a",), "Rule 2: no same side for 15 min after a profit"),
    ("R2b", None, ("2b",), "Rule 2 with the 'stronger signal' exception"),
    ("R3", None, ("3a",), "Rule 3: book and family rest 60 min after a loss"),
    ("R3b", None, ("3b",), "Rule 3, only on the side that lost"),
    ("ALL", "step", ("1after", "2b", "3a"), "All three rules together"),
    ("ALL_strict", "step", ("1after", "2a", "3a"), "All three, rule 2 without the exception"),
    ("X1", "be", ("1after",), "Rule 1 with the stop at entry from +5 %"),
    ("X2", None, ("x2",), "Extra: 30 min pause after two losses in a row"),
    ("ALL_plus", "be", ("1after", "2b", "3a", "x2"), "All three + both extras"),
    ("X3", "be10", (), "Extra: after +10 % the stop is the entry price, nothing more"),
    ("SAFE", None, ("3b", "x2"), "Rule 3 (side that lost) + pause after two losses"),
    ("SAFE_plus", "be10", ("3b", "x2"), "Same + stop at entry after +10 %"),
]
POOL = cond.load_pool()
ACCTS = [(n, v.get("shadow_policy")) for n, v in config.VARIANTS.items() if v.get("conductor")]
_books = {}


def books_for(day, mode):
    """every book's trades that day with the ladder applied; {book: {"trades": [...]}} and the per-book ladder counts."""
    if (day, mode) not in _books:
        out, cnt = {}, {}
        for b, tr in C.load()[day]["books"].items():
            rows = []
            for t in tr:
                if mode is None:
                    rows.append(t); continue
                t2, what = ladder(day, t, mode); rows.append(t2); cnt[what] = cnt.get(what, 0) + 1
            out[b] = {"trades": rows}
        _books[(day, mode)] = (out, cnt)
    return _books[(day, mode)]


def price_at(day, held, when):
    b = bidpath(day, held)
    if b is None:
        return None
    i = int(round(float(when) - float(held["t_in"])))
    return float(b[i]) if 0 <= i < len(b) else None


def account_day(day, policy, mode, on):
    allb, _ = books_for(day, mode)
    order = {n: i for i, n in enumerate(allb)}
    members = sorted(cond.active_entries(POOL, day, TODAY), key=lambda e: cond.priority_key(e, order))
    if policy:
        members = cond.shadow_members(policy, members, order, day, f"policy {policy}")
    bk = {m["book"]: {"trades": [dict(t) for t in allb[m["book"]]["trades"]]} for m in members if m["book"] in allb}
    base = cond.offline_admit(policy or "regime")
    info = {(b, t["t_in"]): t for b, v in bk.items() for t in v["trades"]}
    extra = rules_admit(day, set(on), info) if on else None
    blocked = {}; rows = []

    def admit(trig, m, t, closed, books):
        msg = base(trig, m, t, closed, books)
        if not msg and extra:
            msg = extra(trig, m, t, closed)
            if msg:
                k = msg.split(":")[0]; w = float(t["exit"]) > float(t["entry"]); c = blocked.setdefault(k, [0, 0]); c[0 if w else 1] += 1
                rows.append({"day": day, "time": time.strftime("%H:%M", time.gmtime(float(trig) + 19800)), "book": m["book"], "side": t["rr"], "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "rule": k})
        return msg
    r = AS.simulate_day(day, bk, members, order, reg=SR.REG, admit=admit, price_at=lambda held, when: price_at(day, held, when), bench={},
                        guards=() if policy in ("v1", "normal_duo", "regime") else cond.active_guards(POOL, day, TODAY))
    for x in r["trades"]:
        s = info.get((x["src"], x["t_in"])) or {}
        if s.get("_tsl") and not x.get("takeover"):
            x["_tsl"] = True; x["_own_exit"] = s["_own_exit"]
    blocked["_rows"] = rows
    return r["trades"], blocked


def book_alone(day, book, mode, on):
    bk, _ = books_for(day, mode); tr = sorted(bk.get(book, {"trades": []})["trades"], key=lambda t: t["t_in"])
    if not on:
        return tr
    info = {(book, t["t_in"]): t for t in tr}; extra = rules_admit(day, set(on), info); closed = []
    for t in tr:
        if extra(float(t.get("trigger_t") or t["t_in"]), book, t, closed) is None:
            closed.append(dict(t, src=book, pnl_rs=float(t["exit"]) - float(t["entry"])))
    return closed


def short(sc):
    return {k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10", "days_better_than_four", "days_worse_than_four")}


def main():
    t0 = time.time(); R = {"scenarios": [(a, d) for a, _, _, d in SCEN], "accounts": {}, "books": {}, "ladder_counts": {}, "blocked": {}, "tsl": {}}
    only = sys.argv[1:]                               # optional: account names to run (a quick check)
    for name, policy in ACCTS:
        if only and name not in only:
            continue
        R["accounts"][name] = {}; R["blocked"][name] = {}; R["tsl"][name] = {}
        for sn, mode, on, _ in SCEN:
            by, blk, err = {}, {}, None
            try:
                for d in K.DAYS:
                    by[d], b = account_day(d, policy, mode, on)
                    rows_all = blk.setdefault("_rows", []); rows_all.extend(b.pop("_rows"))
                    for k, v in b.items():
                        c = blk.setdefault(k, [0, 0]); c[0] += v[0]; c[1] += v[1]
            except Exception as ex:                   # an account that cannot be rebuilt offline is reported, not hidden
                err = repr(ex)[:200]
            if err:
                R["accounts"][name][sn] = {"error": err}; continue
            refused = blk.pop("_rows", [])
            sc = K.evaluate(by); R["accounts"][name][sn] = short(sc); R["blocked"][name][sn] = blk
            ts = [x for d in K.DAYS for x in by[d] if x.get("_tsl")]
            R["tsl"][name][sn] = {"n": len(ts), "better": sum(x["exit"] > x["_own_exit"] for x in ts), "worse": sum(x["exit"] < x["_own_exit"] for x in ts),
                                  "sum_pct_points": round(sum(100.0 * (x["exit"] - x["_own_exit"]) / x["entry"] for x in ts), 1)}
            if name == "conductor":
                sc["name"] = sn; sc["blocked"] = blk; sc["refused"] = refused; sc["tsl"] = R["tsl"][name][sn]
                for r_, x in zip(sc["ledger"], [x for d in K.DAYS for x in by[d]]):   # same order while every trade is affordable
                    r_["ladder"] = bool(x.get("_tsl")); r_["own_exit"] = x.get("_own_exit")
                json.dump(sc, open(os.path.join(HERE, f"live_{sn}.json"), "w", encoding="utf-8"), indent=1, default=str)
        a = R["accounts"][name]
        print(f"{name:22s} " + " | ".join(f"{sn} {a[sn]['all36']['end_rs']/1e7:8.2f}cr L{a[sn]['all36']['lost']}/{a[sn]['all36']['trades']}" if "error" not in a[sn] else f"{sn} ERR" for sn in ("base", "R1", "R2", "R3", "ALL", "ALL_plus")), f"[{time.time()-t0:.0f}s]", flush=True)
        json.dump(R, open(os.path.join(HERE, "result.json"), "w", encoding="utf-8"), indent=1, default=str)
    if not only:
        for b in K.BOOKS:
            R["books"][b] = {}
            for sn, mode, on, _ in SCEN:
                by = {d: book_alone(d, b, mode, on) for d in K.DAYS}
                a, _, _ = K._walk(by, K.DAYS); l = K._walk(by, K.LIVE)[0]; c = K._walk(by, K.DAYS, 0.005, 25e5)[0]
                R["books"][b][sn] = {"end_rs": a["end_rs"], "trades": a["trades"], "lost": a["lost"], "fall": a["deepest_fall_pct"], "live_rs": l["end_rs"], "live_trades": l["trades"], "live_lost": l["lost"], "costs_rs": c["end_rs"]}
        for mode in ("step", "pct", "be", "be10"):
            tot = {}
            for d in K.DAYS:
                for k, v in books_for(d, mode)[1].items():
                    tot[k] = tot.get(k, 0) + v
            R["ladder_counts"][mode] = tot
        json.dump(R, open(os.path.join(HERE, "result.json"), "w", encoding="utf-8"), indent=1, default=str)
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
