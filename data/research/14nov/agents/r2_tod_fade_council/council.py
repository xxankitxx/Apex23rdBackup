"""r2_tod_fade_council: one account for the round-1 fade survivors, with a clock and day-type scheduler.

STREAMS (each keeps its own exit ladder; signal lists come from the round-1 generator files, unchanged):
  orbL   opening/gen_orb_late.py      fade the late first break of the 30- and 60-min opening range (normal days)
  f3rt   exits_fade/gen_fade3_rt60.py f20 / f60 / orb15 fades on the 60 %-retrace reversion ladder (normal + expiry)
  f3tp   exits_fade/gen_fade3_tp20.py the same entries on the +20 % target ladder (normal + expiry)
  s10    tod_regimes S10 fade (10-min move of 0.2 day-sigmas, one per side per 10 min) at ANY time; the scheduler
         applies the clock (normal + expiry, default ladder)
  s60f   tod_regimes S60 follow (60-min move of 0.5 day-sigmas) at any time (the afternoon trend option)
  xf     squeeze/gen_xfade.py         day-extreme break fade, own ladder (normal days)
  thr    heavyweights/gen_thrust.py   heavyweight breadth thrust fade (normal days, needs captured minute data)
  hmm    regime/gen_hmm_fadecalm.py   S10-type fade when the 2-state HMM says calm (normal + expiry)
  pb     the champion's 20-minute pullback (fam.sig_pb, champion parameters), as a schedulable trend stream

BANK: every signal of every stream is priced INDEPENDENTLY, exactly as arena.run_day prices a taken signal
(arena.pick_strike, arena._price, fastlab.exit_ladder, the stream's own ladder over the day-type default).
A schedule is then replayed exactly as run_day would replay the merged signal list: time order (ties by priority),
skip while i < free, free = i_out + cool. Untradeable signals (no strike / no price / no fill) never change free in
run_day, so they are simply absent from the bank. Day lists and statistics come from arena itself.
Everything a stream reads is rows <= i (the round-1 generators were each checked for this by the skeptic)."""
import os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
AG = os.path.dirname(HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL
import lab1s, fam

sys.path.insert(0, os.path.join(AG, "tod_regimes"))
import tod

GEN = {
    "orbL": os.path.join(AG, "opening", "gen_orb_late.py"),
    "f3rt": os.path.join(AG, "exits_fade", "gen_fade3_rt60.py"),
    "f3tp": os.path.join(AG, "exits_fade", "gen_fade3_tp20.py"),
    "xf": os.path.join(AG, "squeeze", "gen_xfade.py"),
    "thr": os.path.join(AG, "heavyweights", "gen_thrust.py"),
    "hmm": os.path.join(AG, "regime", "gen_hmm_fadecalm.py"),
}
_S10 = tod.make(regimes=[(0, 10 ** 6, "fade", ["S10"])], z=dict(S10=0.2, S60=0.5))
_S60F = tod.make(regimes=[(0, 10 ** 6, "follow", ["S60"])], z=dict(S10=0.2, S60=0.5))


def _pb(ctx):
    if ctx["D"]["dte0"]:
        return []
    return fam.sig_pb(ctx["D"], ctx["X"], W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0)


_FN = {}
TP20_N = dict(tp=0.20, sl=0.25, hold=2700, trail=999.0, floor=None)     # exits_fade's fixed-target reversion ladder
TP20_E = dict(hold=2700)


def _tp(fn):
    """the same entries on the fade3_tp20 reversion ladder (normal days) / the 45-minute expiry ladder."""
    def f(ctx):
        ex = TP20_E if ctx["D"]["dte0"] else TP20_N
        return [(s[0], s[1], s[2], dict(ex)) for s in (fn(ctx) or [])]
    return f


def stream_fns():
    if not _FN:
        for k, p in GEN.items():
            _FN[k] = arena.load_gen(p)
        _FN["s10"] = _S10; _FN["s60f"] = _S60F; _FN["pb"] = _pb
        _FN["s10tp"] = _tp(_S10); _FN["orbLtp"] = _tp(_FN["orbL"])
    return _FN


def price_each(ctx, sigs, stream):
    """arena.run_day's per-signal pricing with the position gate removed: every signal priced as if taken."""
    D = ctx["D"]
    mode = "realiv" if arena.has_wx(ctx["day"]) else ("model" if not D["dte0"] else None)
    if mode is None:
        return []
    base = arena.EXP if D["dte0"] else arena.NORM
    out = []; cache = {}
    for s in sigs:
        i, side, tag = int(s[0]), s[1], s[2]
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        P = dict(base, **{k: v for k, v in ex.items() if k in ("sl", "trail", "hold", "floor", "ptrail", "tp", "dt", "cool")})
        P["dt"] = max(float(P.get("dt", base["dt"])), 0.52)
        if i < base["t0"] or i > base["t1"] or side not in ("CE", "PE"):
            continue
        K = arena.pick_strike(D, i, side, P["dt"])
        if K is None:
            continue
        key = (K, side)
        if key not in cache:
            px, how = arena._price(D, K, side, mode)
            if px is None:
                cache[key] = None
            else:
                o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                c = 0 if side == "CE" else 1
                o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                cache[key] = (Dm, how)
        if cache[key] is None:
            continue
        Dm, how = cache[key]
        ext = None
        if ex.get("stall"):
            ext = fam.stall(*ex["stall"])
        t = FL.exit_ladder(Dm, i, side, 0, P, ext)
        if t is None:
            continue
        t.update(day=ctx["day"], tag=tag, dte=D["dte"], price=how, minute=i // 60, i_sig=i, stream=stream,
                 cool=int(P.get("cool", 60)))
        out.append(t)
    return out


def day_types_of(split):
    """exactly arena.evaluate's day lists."""
    days = arena.sessions(split)
    out = {}
    for typ in ("normal", "expiry"):
        out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return out


def build(split, path, streams=None, days=None):
    fns = stream_fns()
    streams = streams or list(fns)
    days = days or arena.sessions(split)
    rows = []; t0 = time.time(); n = 0
    for d in days:
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        n += 1
        for s in streams:
            sig = fns[s](ctx) or []
            rows += price_each(ctx, sig, s)
        if n % 10 == 0:
            print(f"  {split} {n} sessions {time.time() - t0:.0f}s rows {len(rows)}", flush=True)
    B = pd.DataFrame(rows)
    B["typ"] = np.where(B.dte == 0, "expiry", "normal")
    B.to_parquet(path)
    print(f"built {split}: {n} sessions, {len(B)} priced signals, {time.time() - t0:.0f}s", flush=True)
    return B


# ── schedule replay ──────────────────────────────────────────────────────────────────────────────────────────────
def hm(s):
    """'10:15' -> seconds from 09:15:00"""
    h, m = map(int, s.split(":"))
    return (h * 60 + m - (9 * 60 + 15)) * 60


def select(B, units, typ):
    """units = [(stream, t_from 'HH:MM', t_to 'HH:MM' (exclusive), tag filter or None)], in priority order.
    Returns the bank rows each unit admits, with its priority."""
    parts = []
    for k, u in enumerate(units):
        st, a, b = u[0], hm(u[1]), hm(u[2])
        tags = u[3] if len(u) > 3 else None
        m = (B.stream == st) & (B.typ == typ) & (B.i_sig >= a) & (B.i_sig < b)
        if tags:
            m &= B.tag.isin(tags)
        parts.append(B[m].assign(_prio=k))
    if not parts:
        return B.iloc[:0].assign(_prio=0)
    return pd.concat(parts, ignore_index=True)


def _dedupe(S, dedupe):
    """signal-level dedupe (a generator can do it): drop a signal when a kept signal on the same side came less than
    `dedupe` seconds before it (any stream). S sorted by day, i_sig, priority."""
    keep = np.ones(len(S), bool); last = {}
    dv, iv, sv = S.day.to_numpy(), S.i_sig.to_numpy(), S.side.to_numpy()
    for k in range(len(S)):
        key = (dv[k], sv[k])
        if key in last and iv[k] - last[key] < dedupe:
            keep[k] = False
            continue
        last[key] = iv[k]
    return S[keep]


def replay(B, units, typ, dedupe=None):
    """run_day on the merged signals: time order, ties by priority, skip while i < free, free = i_out + cool."""
    S = select(B, units, typ)
    if not len(S):
        return S
    S = S.sort_values(["day", "i_sig", "_prio"], kind="mergesort")
    if dedupe:
        S = _dedupe(S, dedupe)
    keep = []
    for day, g in S.groupby("day", sort=False):
        free = -1
        for r in g.itertuples():
            if r.i_sig < free:
                continue
            keep.append(r.Index); free = r.i_out + r.cool
    return S.loc[keep].rename(columns={"_prio": "prio"})


def make(spec, dedupe=None, tag="council"):
    """a schedule -> an arena generator that reproduces replay(): the units' signals in (i, priority) order
    (run_day's sort is stable), the same signal-level dedupe; tags carry the stream name."""
    def signals(ctx):
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        fns = stream_fns(); cache = {}; out = []
        for k, u in enumerate(spec.get(typ, [])):
            st, a, b = u[0], hm(u[1]), hm(u[2])
            tags = u[3] if len(u) > 3 else None
            if st not in cache:
                cache[st] = fns[st](ctx) or []
            for s in cache[st]:
                i = int(s[0])
                if a <= i < b and (not tags or s[2] in tags):
                    ex = s[3] if len(s) > 3 else None
                    out.append((i, k, s[1], f"{tag}:{st}:{s[2]}", ex))
        out.sort(key=lambda r: (r[0], r[1]))
        if dedupe:
            kept = []; last = {}
            for r in out:
                if r[2] in last and r[0] - last[r[2]] < dedupe:
                    continue
                last[r[2]] = r[0]; kept.append(r)
            out = kept
        return [(i, side, t, ex) if ex else (i, side, t) for i, k, side, t, ex in out]
    return signals


def score(T, days, C=None):
    """arena.stats alone, and pooled with the champion (champion first on a tie, arena.pool). Also the champion
    trades displaced and the 'neutral' score = the idea's trades that survive in the pool, compounded per day."""
    r = arena.stats(T, days)
    if C is not None:
        Ct = C[C.day.isin(days)]
        both = arena.pool(Ct, T) if len(T) else Ct
        sc, sb = arena.stats(Ct, days), arena.stats(both, days)
        r.update(champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), pooled_trades=sb.get("trades", 0))
        if len(T):
            mine = both[both["stream"].notna()]
            kept_c = both[both["stream"].isna()]
            r["idea_in_pool"] = arena.stats(mine, days).get("day_sum", 0)
            r["champ_displaced"] = int(len(Ct) - len(kept_c))
            dc = Ct.merge(kept_c[["day", "i_in"]], on=["day", "i_in"], how="left", indicator=True)
            r["displaced_ret"] = round(dc[dc._merge == "left_only"].ret.sum(), 1)
    return r


def halves(T, days, C=None, mid="2026-07-29"):
    a = [d for d in days if d < mid]; b = [d for d in days if d >= mid]
    return score(T[T.day.isin(a)] if len(T) else T, a, C), score(T[T.day.isin(b)] if len(T) else T, b, C)
