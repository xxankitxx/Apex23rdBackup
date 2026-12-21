"""b04_swap helpers: conditional exits from the tape and swap rules. Nothing outside this folder is changed."""
import sys, os, json, datetime as dt
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import numpy as np, akit as AK
HERE = os.path.dirname(os.path.abspath(__file__))
fam, loss, tod = AK.fam, AK.loss, AK.tod
_D = lambda s: dt.date.fromisoformat(s)
def dte(day): return min((_D(e) - _D(day)).days for e in list(AK.BK.EXPIRY) + ["2026-12-15"] if _D(e) >= _D(day))
def hr(t): return tod(float(t["t_in"]))
def day_move(day, when):
    """future now minus the future one minute after the open (known at 'when')."""
    return AK.fut(day, when) - AK.fut(day, AK.tape(day)["t_open"] + 60)
def with_day(day, t):
    return (1 if t["rr"] == "CE" else -1) * day_move(day, float(t["t_in"]))

def _sell(t, b, s, why):
    e = float(t["entry"]); t2 = dict(t); to = float(t["t_in"]) + s
    t2.update(exit=float(b[s]), t_out=to, _out=to, ret_pct=round(100.0 * (float(b[s]) / e - 1.0), 3), reason=why)
    if t2.get("pnl_rs") is not None and t.get("qty"): t2["pnl_rs"] = round((float(b[s]) - e) * float(t["qty"]), 2)
    return t2

def exit_x(cond, kind, X, M=None, Y=None):
    """exit change for trades where cond(day, book, t) is true (cond reads only what is known at entry).
    kind 'tp'  : sold at the bid the first second the bid is X % or more over the entry.
    kind 'hold': sold at the bid after M minutes if still open.
    kind 'futx': sold when the future has crossed back Y points beyond its entry-second level (against the trade), from second 30.
    kind 'tpm' : the take at X % applies only in the first M minutes.
    kind 'tpd' : after M minutes, the take drops to X % (sold the first second from minute M the bid is X %+ up)."""
    def xf(day, book, t):
        if not cond(day, book, t): return t
        b = AK.path(day, t)
        if b is None: return t
        e = float(t["entry"]); n = int(round(float(t["t_out"]) - float(t["t_in"]))); n = min(n, len(b))
        if n < 2: return t
        a = np.asarray(b[:n], float)
        if kind in ("tp", "tpm", "tpd"):
            lo = 1; hi = n
            if kind == "tpm": hi = min(n, int(M * 60) + 1)
            if kind == "tpd": lo = min(n, int(M * 60))
            w = np.where(np.isfinite(a[lo:hi]) & (a[lo:hi] >= e * (1 + X / 100.0)))[0]
            return _sell(t, b, lo + int(w[0]), "B04 TAKE") if len(w) else t
        if kind == "hold":
            s = int(M * 60)
            return _sell(t, b, s, "B04 HOLD") if s < n and np.isfinite(a[s]) else t
        if kind == "futx":
            f = AK.tape(day); fm = np.asarray(f["fmid"], float); i0 = int(float(t["t_in"]) - f["t_open"])
            if i0 < 0 or i0 >= len(fm) or not np.isfinite(fm[i0]): return t
            sg = 1 if t["rr"] == "CE" else -1; seg = fm[i0:i0 + n]
            w = np.where(np.isfinite(seg) & (sg * (seg - fm[i0]) <= -Y))[0]; w = w[w >= 30]
            for s in w:
                if s < n and np.isfinite(a[s]): return _sell(t, b, int(s), "B04 FUTX")
            return t
        return t
    return xf

def chain(*xs):
    def xf(day, book, t):
        for x in xs: t = x(day, book, t)
        return t
    return xf

def show(name, extra=None, xform=None, spec=None, base=None, two=True):
    by, ref = AK.run(extra=extra, xform=xform, spec=spec, base=base); o = AK.score(by, ref)
    t2 = AK.two(extra=extra, xform=xform, spec=spec, base=base) if two else None
    print(AK.line(name, o, t2), flush=True)
    return by, ref, o, t2

def brief(name, o, t2=None, **kw):
    a = o["all36"]
    d = dict(name=name, lost=a["lost"], trades=a["trades"], lost_change=o["lost_change"], end_rs=a["end_rs"], x=o["x"], x_first18=o["x_first18"], x_last18=o["x_last18"], x_live=o["x_live"],
             x_costs=o["x_costs"], x_nobig=o["x_nobig"], fall=a["deepest_fall_pct"], big=o["big_wins"], alpha_big=o["alpha_big_wins"], refused=o["extra_refused"], days=o["days"],
             passes=o["passes"], strict=o["passes_strict"])
    if t2: d["dec14_15"] = [t2["lost"], t2["trades"], t2["end_rs"]]
    d.update(kw); return d

# ---------------------------------------------------------------- swaps
YC = {
 "brk_pre13": ("noise_brk", lambda d, t: hr(t) < 13),
 "brk_any": ("noise_brk", lambda d, t: True),
 "edge_1113": ("apex_edge", lambda d, t: 11 <= hr(t) < 13),
 "lead_14": ("ts_c20_9y", lambda d, t: hr(t) >= 14),
}
def swap(yc, Z, mode="opp", N=30, refuse=True, zcond=None):
    """In condition yc the alpha book Y is not taken (refuse=True); book Z may trade only within N minutes after a Y paper entry in that
    condition, on the same / opposite side ('same' / 'opp' / 'any'). Z's own result is never read; Y's paper entry time is known when it happens."""
    Y, cond = YC[yc] if isinstance(yc, str) else yc
    Zs = (Z,) if isinstance(Z, str) else tuple(Z)
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if b in Zs:
            for y in ctx["all"].get(Y, []):
                ti = float(y["t_in"])
                if trig - 60 * N <= ti < trig and cond(day, y) and (mode == "any" or (y["rr"] == t["rr"]) == (mode == "same")):
                    if zcond is None or zcond(day, trig, t): return None
            return "filler outside its window (b04 swap)"
        if refuse and b == Y and cond(day, t): return "swapped: %s not taken here" % Y
        return None
    return rule

def after_refusal(Z, mode="opp", N=30, kinds=None):
    """base rule: alpha's own rules, remembering each refusal (time, book, side); Z may trade only within N minutes after one."""
    Zs = (Z,) if isinstance(Z, str) else tuple(Z)
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]; st = ctx["state"].setdefault("b04ref", [])
        if b in Zs:
            ok = any(trig - 60 * N <= tr < trig and (mode == "any" or (s == t["rr"]) == (mode == "same")) and (kinds is None or k in kinds) for tr, s, k in st)
            if not ok: return "filler outside its window (b04 refusal)"
            return AK.ALPHA(day, trig, m, t, closed, ctx)
        msg = AK.ALPHA(day, trig, m, t, closed, ctx)
        if msg and "filler outside" not in msg:
            k = "B" if msg == "B" else "allrest" if "all rest" in msg else "OR" if "Opening" in msg else "rest"
            st.append((float(trig), t["rr"], k))
        return msg
    return rule

YC.update({
 "orb_pe": ("spot_orb45", lambda d, t: t["rr"] == "PE"),
 "orb_any": ("spot_orb45", lambda d, t: True),
 "brk_dte1": ("noise_brk", lambda d, t: dte(d) == 1),
 "edge_any": ("apex_edge", lambda d, t: True),
 "edge_1112": ("apex_edge", lambda d, t: 11 <= hr(t) < 12),
 "edge_1114": ("apex_edge", lambda d, t: 11 <= hr(t) < 14),
 "edge_10h13": ("apex_edge", lambda d, t: 10.5 <= hr(t) < 13),
 "edge_1213": ("apex_edge", lambda d, t: 12 <= hr(t) < 13),
 "edge_1011": ("apex_edge", lambda d, t: 10 <= hr(t) < 11),
 "edge_1314": ("apex_edge", lambda d, t: 13 <= hr(t) < 14),
 "edge_11p": ("apex_edge", lambda d, t: hr(t) >= 11),
 "lead_any": ("ts_c20_9y", lambda d, t: True),
})
def multi(ycs, Z, mode="opp", N=15, refuse=(), first=True):
    """Z may trade only within N minutes after a paper entry of any condition in ycs (side rule 'opp'/'same'/'any');
    the alpha book is not taken in the conditions named in refuse. Put FIRST (base=both(this, AK.ALPHA)) so refusal counts are clean."""
    ycs = [YC[y] if isinstance(y, str) else y for y in ycs]; rf = [YC[y] if isinstance(y, str) else y for y in refuse]; Zs = (Z,) if isinstance(Z, str) else tuple(Z)
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if b in Zs:
            for Y, cond in ycs:
                for y in ctx["all"].get(Y, []):
                    ti = float(y["t_in"])
                    if trig - 60 * N <= ti < trig and cond(day, y) and (mode == "any" or (y["rr"] == t["rr"]) == (mode == "same")): return None
            return "filler outside its window (b04 swap)"
        for Y, cond in rf:
            if b == Y and cond(day, t): return "swapped: %s not taken here" % Y
        return None
    return rule
def based(rule): return AK.both(rule, AK.ALPHA)
