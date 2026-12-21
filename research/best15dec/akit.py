"""15 Dec 2026 (owner): toolkit for work on conductor_alpha. Read-only research; nothing in the system changes.
    import akit as AK
    by, ref = AK.run(extra=None, xform=None, spec=None)     # conductor_alpha on the 36 days, plus your extra rule / exit change / extra books
    o = AK.score(by, ref)                                   # every figure, compared with conductor_alpha; o["passes"] = fewer losers AND more money
    print(AK.line("name", o));  AK.save(folder, "name", by, "how, in plain words", ref)
    AK.two(extra=None, xform=None, spec=None)               # the same on 14 and 15 Dec (live records, NOT used to choose anything)
conductor_alpha = today's four (ts_c20_9y Leader, spot_orb45, apex_edge, noise_brk) + extra book spot_pb45 (the filler) under:
  filter B (Leader refused when its option IV one second before the signal is under 15.0), rule G (Leader rests 60 min on the side it
  lost; one family loses twice running -> all books rest 30 min), filler only 60 min after a losing Leader trade on that side,
  Leader rests 45 min after ANY book's loss on that side, Opening range only on the open's side.
  Check figures: 79 lost of 227 trades, Rs 17,61,83,43,59,05 (1,76,18,34,35,905); live 10 days Rs 23,36,228; real costs Rs 3.26 crore;
  14-15 Dec: Rs 1,00,000 -> Rs 75,719 (9 lost of 18).
extra is rule(day, trig, m, t, closed, ctx) -> reason string or None, asked after alpha's own rules said yes.
  m["book"]; t = the candidate trade (t["rr"] 'CE'/'PE', t["strike"], t["entry"], t["t_in"], t.get("signal_trig"), t.get("spot_in"),
  t.get("delta_in"); its exit / ret_pct / t_out are the FUTURE: never decide with them); closed = the account's finished trades today
  (src, rr, t_in, t_out, entry, exit, pnl_rs); ctx = {"day", "lead", "feat" (Greeks 1 s before the signal: iv, delta, theta_pct_min, dte,
  spread_pct, premium, d_iv_60 ...; research/greeks15dec/feat.py; may be None), "all" {book: [paper trades today]} (use only t_out <= trig),
  "state": {} yours per day}.
xform(day, book, trade) -> trade lets you change an EXIT from the tape: see AK.timecheck in flat.py for the pattern (AK.path(day, t) is the
  option's bid each second from the entry second). spec lets you add books: AK.spec_with("book1", ...). An added book needs a rule that says when it may trade.
Tape: AK.tape(day) -> dict with "fmid" (future, per second), "fwd", "t_open", "T", "K", "opt"; AK.fut(day, when) = future price at a moment (never later).
Honest counting: AK.score counts days better/worse only where the trades differ; o["extra_refused"] = [losers, winners under 20 %, wins of 20 %+] your rule turned away."""
import copy, json, os, pickle, sys, time
sys.argv = sys.argv[:1]
import numpy as np
import bkit as BK, bverify as V
K, fam, loss, tod, both = BK.K, BK.fam, BK.loss, BK.tod, BK.both
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"; FB = "spot_pb45"; NEW = ["2026-12-14", "2026-12-15"]
sys.path.insert(0, os.path.join(ROOT, "research", "greeks15dec"))


def _filler(mins=60, book=FB):
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] != book: return None
        ok = any(loss(x) and fam(x["src"]) == "Leader" and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * mins for x in closed)
        return None if ok else "filler outside its window"
    return rule


SPEC = {**BK.CONDUCTORS["four"], "extra": [FB]}
ALPHA = both(_filler(), V.G(), V.B(15.0), V.L45(), V.ORopen)
PARTS = {"filler": _filler, "G": V.G, "B": V.B, "L45": V.L45, "ORopen": V.ORopen}        # to rebuild alpha with a part changed


def spec_with(*books):
    return {**SPEC, "extra": [FB] + list(books)}


def _load_new():
    p = os.path.join(HERE, "akit_newdays.pkl")
    if os.path.exists(p):
        return pickle.load(open(p, "rb"))
    import feat as GF
    out = {}
    for d in NEW:
        J = json.load(open(os.path.join(ROOT, "data", "paper", d + ".json"), encoding="utf-8")); books = {}; fe = {}
        for b, x in J.items():
            if b not in K.BOOKS or not isinstance(x, dict) or "trades" not in x: continue
            tr = sorted([dict(t) for t in x["trades"] if t.get("exit") is not None and t.get("rr") in ("CE", "PE") and t.get("ret_pct") is not None and t.get("t_in")], key=lambda t: t["t_in"])
            books[b] = tr
            for t in tr:
                try: f = GF.features(d, t)
                except Exception: f = None
                if f: fe[(d, b, round(float(t["t_in"])))] = f
        out[d] = {"books": books, "feat": fe}
    pickle.dump(out, open(p, "wb")); return out


_N = _load_new(); _D = BK.C.load()
for _d in NEW:
    _D[_d] = {"src": "live", "books": _N[_d]["books"]}; BK.FE.update(_N[_d]["feat"])
_T = {}


def tape(day):
    if day not in _T: _T[day] = BK.R.fl(day)
    return _T[day]


def fut(day, when):
    f = tape(day); a = np.asarray(f["fmid"], float); i = int(min(max(float(when) - f["t_open"], 0), len(a) - 1))
    while i > 0 and not np.isfinite(a[i]): i -= 1
    return float(a[i])


_P = {}


def path(day, t):
    k = (day, t["strike"], t["rr"], round(float(t["t_in"])))
    if k not in _P: _P[k] = BK.L.bidpath(day, t)
    return _P[k]


def _clean(ref):
    return [r for r in ref if "filler outside" not in r["rule"]]


def run(extra=None, xform=None, spec=None, base=None, days=None):
    by, ref = BK.run(spec or SPEC, both(base or ALPHA, extra) if extra else (base or ALPHA), days=days or K.DAYS, xform=xform)
    return by, _clean(ref)


_A = {}


def alpha():
    if not _A:
        by, ref = run(); _A["by"] = by; _A["ref"] = ref; _A["sc"] = K.evaluate(by); _A["keys"] = {(r["day"], r["time"], r["book"]) for r in ref}
    return _A


def score(by, ref):
    A = alpha(); o, sc = BK.summary(by, ref, A["by"]); a = A["sc"]
    new = [r for r in ref if (r["day"], r["time"], r["book"]) not in A["keys"]]
    o["extra_refused"] = [sum(r["ret_pct"] <= 0 for r in new), sum(0 < r["ret_pct"] < 20 for r in new), sum(r["ret_pct"] >= 20 for r in new)]
    o["x"] = round(o["all36"]["end_rs"] / a["all36"]["end_rs"], 3); o["x_first18"] = round(o["first18"]["end_rs"] / a["first18"]["end_rs"], 3); o["x_last18"] = round(o["last18"]["end_rs"] / a["last18"]["end_rs"], 3)
    o["x_live"] = round(o["live10"]["end_rs"] / a["live10"]["end_rs"], 3); o["x_costs"] = round(o["real_costs"]["end_rs"] / a["real_costs"]["end_rs"], 3); o["x_nobig"] = round(o["no_big_days"]["end_rs"] / a["no_big_days"]["end_rs"], 3)
    o["big_wins"] = sum(r["ret_pct"] >= 20 for r in sc["ledger"]); o["alpha_big_wins"] = sum(r["ret_pct"] >= 20 for r in a["ledger"]); o["worst_day_pct"] = sc["all36"]["worst_day_pct"]
    o["lost_change"] = o["all36"]["lost"] - a["all36"]["lost"]
    o["passes"] = bool(o["lost_change"] < 0 and o["x"] > 1.0)
    o["passes_strict"] = bool(o["passes"] and o["x_first18"] >= 1.0 and o["x_last18"] >= 1.0 and o["x_live"] >= 1.0 and o["x_costs"] >= 1.0)
    return o


def two(extra=None, xform=None, spec=None, base=None):
    by, ref = {}, []
    for d in NEW:
        by[d], r = BK.account_day(d, spec or SPEC, both(base or ALPHA, extra) if extra else (base or ALPHA), xform); ref += _clean(r)
    s, rows, _ = K._walk(by, NEW)
    return {"end_rs": s["end_rs"], "trades": s["trades"], "lost": s["lost"], "ledger": rows, "refused": ref}


def line(name, o, t2=None):
    a = o["all36"]
    return (f"{name:34s} L{a['lost']:3d}/{a['trades']:3d} ({o['lost_change']:+d}) x{o['x']:.3f} f18 x{o['x_first18']:.2f} l18 x{o['x_last18']:.2f} live x{o['x_live']:.2f} costs x{o['x_costs']:.2f} nobig x{o['x_nobig']:.2f} "
            f"fall {a['deepest_fall_pct']:.0f} big {o['big_wins']}/{o['alpha_big_wins']} ref {o['extra_refused']} days {o['days']} {'PASS' if o['passes'] else '----'}{' STRICT' if o['passes_strict'] else ''}"
            + (f" | 14-15 Dec {t2['lost']}/{t2['trades']} Rs {t2['end_rs']:,}" if t2 else ""))


def save(folder, name, by, how, ref=None):
    return BK.save(folder, name, by, how, ref or [])


def timecheck(M, X, kind="now", books=None):
    """exit change: at minute M the trade is sold at the bid when it is under X % (kind 'now') or has never been X % up ('peak')."""
    def xf(day, book, t):
        if books and book not in books and fam(book) not in books: return t
        b = path(day, t)
        if b is None: return t
        e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"]))); s = int(M * 60)
        if s >= n or s >= len(b) or not np.isfinite(b[s]): return t
        r = 100.0 * (float(b[s]) / e - 1.0); pk = 100.0 * (float(np.nanmax(b[1:s + 1])) / e - 1.0)
        if (r if kind == "now" else pk) >= X: return t
        t2 = dict(t); to = float(t["t_in"]) + s; t2.update(exit=float(b[s]), t_out=to, _out=to, ret_pct=round(r, 3), reason="TIMECHECK")
        if t2.get("pnl_rs") is not None and t.get("qty"): t2["pnl_rs"] = round((float(b[s]) - e) * float(t["qty"]), 2)
        return t2
    return xf


if __name__ == "__main__":
    A = alpha(); print(K.line("conductor_alpha", A["sc"])); t = two(); print("14-15 Dec", t["lost"], t["trades"], t["end_rs"])
    by, ref = run(xform=timecheck(20, -5)); print(line("alpha + minute 20, 5 % down", score(by, ref), two(xform=timecheck(20, -5))))
