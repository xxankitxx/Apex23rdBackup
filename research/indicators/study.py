"""6 Dec: what followed every indicator turn and every setup event on the recorded sessions.

RULES, written before any result was looked at:
  * an event = an indicator's reading TURNING bullish (buy a call) or bearish (buy a put), or a setup completing;
  * the trade measured: the option at the strike nearest the future, bought at the ASK one second after the bar
    closes; everything after is read off the BID (what it could be sold for);
  * labels: +10 points before -10 within 30 minutes (w10); +20 before -10 (w20); a dip of 5 points inside the first
    three minutes before any 5-point gain (dip5); best and worst bid against the entry in 30 minutes; seconds to +10;
    ev10 = points if sold at the first of +10, -10 or 30 minutes;
  * one event at a time per indicator and side: a new one is skipped until the last one resolved;
  * no entry in a feed blackout, none in the last 35 minutes (the 30-minute window must fit);
  * the yardstick is the SAME trade taken at every fifth minute with no reason at all ("base"): an indicator is
    worth something only if it beats that, in both halves of the days.
Everything here is in-sample on 32 recorded days: there is no independent check behind these numbers.

  py -3.13 research/indicators/study.py            (about five minutes; not during market hours)
"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from apex import fastlab as FL, config
from apex.engine import indicators as IND, phases as PH, setups as SU

WIN, TGT, STOP, T2, DIPW, DIP = 1800, 10.0, 10.0, 20.0, 180, 5.0
LAST_B = 375 - 36
BUCKETS = (-999, -40, -25, -12, 12, 25, 40, 999)


def label(L, i, side):
    """the trade at second i (ask), followed on the bid. None if there is no live quote."""
    F = L.fut[i]
    if not np.isfinite(F):
        return None
    ks = np.unique(L.K)
    k0 = int(ks[np.argmin(np.abs(ks - F))])
    q = L.col.get((k0, "CE" if side > 0 else "PE"))
    if q is None:
        return None
    e = float(L.ask[i, q])
    if not (np.isfinite(e) and e > 5.0) or L.age[i, q] > 5:
        return None
    b = L.bid[i + 1:i + 1 + WIN, q].astype(float) - e
    if len(b) < WIN or not np.isfinite(b).any():
        return None
    b = np.where(np.isfinite(b), b, -1e9 * 0 + np.nan)
    up10 = np.flatnonzero(b >= TGT)
    dn10 = np.flatnonzero(b <= -STOP)
    up20 = np.flatnonzero(b >= T2)
    t_up, t_dn, t_20 = (int(x[0]) if len(x) else WIN + 1 for x in (up10, dn10, up20))
    w10 = 1 if t_up < t_dn else (0 if t_dn < t_up else -1)                   # -1 = neither inside the window
    w20 = 1 if t_20 < t_dn else 0
    d5 = np.flatnonzero(b[:DIPW] <= -DIP)
    u5 = np.flatnonzero(b[:DIPW] >= DIP)
    dip = 1 if len(d5) and (not len(u5) or d5[0] < u5[0]) else 0
    end = min(t_up, t_dn)
    ev10 = TGT if w10 == 1 else (-STOP if w10 == 0 else float(b[WIN - 1]) if b[WIN - 1] == b[WIN - 1] else 0.0)
    return dict(e=e, w10=w10, w20=w20, dip=dip, mfe=float(np.nanmax(b)), mae=float(np.nanmin(b)),
                t10=t_up if w10 == 1 else -1, ev10=ev10, dur=min(end, WIN))


def one_day(day):
    D, L, B = C.load(day)
    T = B.table()
    R = IND.compute(T)
    E = SU.compute(T)
    d0 = T.d0
    black = np.asarray(D.get("black", np.zeros(FL.N, bool)), bool)
    rows = []

    def take(kind, iid, ev):
        busy = {1.0: -1, -1.0: -1}
        for b in np.flatnonzero(ev != 0):
            if b < 1 or b > LAST_B:
                continue
            sg = float(ev[b])
            i = b * 60 + 60 + 1
            if i <= busy[sg] or black[i]:
                continue
            r = label(L, i, sg)
            if r is None:
                continue
            busy[sg] = i + r["dur"]
            r.update(kind=kind, id=iid, day=day, b=int(b), side=int(sg), exp=bool(D["dte0"]))
            rows.append(r)
    S = {}
    for iid in IND.IDS:
        s = R[iid][0][d0:]
        S[iid] = s
        prev = np.concatenate(([np.nan], s[:-1]))
        turn = np.where((s != 0) & np.isfinite(s) & (s != prev) & np.isfinite(prev), s, 0.0)
        take("ind", iid, turn)
    for sid in SU.IDS:
        take("setup", sid, E[sid][d0:])
    # 6 Dec: the four phases and the five scores (apex/engine/phases.py). Rules fixed before the run: a phase event =
    # the phase turning to pressure, breakthrough or expansion with a direction (trade that direction); a score is
    # "high" at +50 or more (call) and "low" at -50 or less (put); the composite at +30 / -30.
    PHV = PH.compute(T, R)
    ph, pdir = PHV["phase"][d0:], PHV["pdir"][d0:]
    key = np.nan_to_num(ph) * 10 + np.nan_to_num(pdir)
    prevk = np.concatenate(([np.nan], key[:-1]))
    for code in (2, 3, 4):
        take("phase", f"p{code}", np.where((ph == code) & (pdir != 0) & (key != prevk) & np.isfinite(prevk), pdir, 0.0))
    # the yardstick, and the count of indicators
    M = np.array([S[i] for i in IND.IDS])
    bull, bear = np.nansum(M > 0, axis=0), np.nansum(M < 0, axis=0)
    net = bull - bear
    cat = {c: np.nansum(M[[k for k, i in enumerate(IND.IDS) if IND.META[i]["cat"] == c]], axis=0) for c, _ in IND.CATS}
    for b in range(20, LAST_B, 5):
        i = b * 60 + 60 + 1
        if black[i]:
            continue
        for sg in (1.0, -1.0):
            r = label(L, i, sg)
            if r is None:
                continue
            r.update(kind="base", id="base", day=day, b=int(b), side=int(sg), exp=bool(D["dte0"]), net=int(net[b]),
                     bull=int(bull[b]), bear=int(bear[b]), **{"c_" + c: float(v[b]) for c, v in cat.items()},
                     ph=float(ph[b]), pdir=float(pdir[b]), **{"s_" + k: float(PHV[k][d0 + b]) for k in [x[0] for x in PH.SCORES] + ["composite"]})
            rows.append(r)
    return rows


def summ(g):
    """the counted record of a set of events."""
    n = len(g)
    if not n:
        return dict(n=0)
    dec = g[g.w10 >= 0]
    return dict(n=int(n), days=int(g.day.nunique()), per_day=round(n / max(1, g.day.nunique()), 1),
                w10=round(float((g.w10 == 1).mean()), 3), l10=round(float((g.w10 == 0).mean()), 3),
                w20=round(float(g.w20.mean()), 3), dip=round(float(g.dip.mean()), 3),
                mfe=round(float(g.mfe.median()), 1), mae=round(float(g.mae.median()), 1),
                t10=int(g.t10[g.t10 >= 0].median()) if (g.t10 >= 0).any() else None,
                ev10=round(float(g.ev10.mean()), 2))


def main():
    import pandas as pd
    from multiprocessing import Pool
    t0 = time.time()
    days = [d for d in FL.days() if d >= "2026-10-21"]              # the first day has no earlier session for the levels
    with Pool(4) as p:
        allr = p.map(one_day, days, chunksize=1)
    X = pd.DataFrame([r for rs in allr for r in rs])
    X.to_parquet(os.path.join(C.OUT, "events.parquet"))
    half = sorted(X.day.unique())
    h1 = set(half[:len(half) // 2])
    X["half"] = np.where(X.day.isin(h1), 1, 2)
    base = X[X.kind == "base"]
    rec = dict(version=1, made=time.strftime("%Y-%m-%d %H:%M"), days=len(half), first=half[0], last=half[-1],
               rule="option nearest the money bought at the ask one second after the bar; +10 points before -10 on the bid, within 30 minutes",
               base={}, ind={}, setup={}, count=[], cats={})
    for sg, nm in ((1, "bull"), (-1, "bear")):
        g = base[base.side == sg]
        rec["base"][nm] = dict(summ(g), h1=summ(g[g.half == 1]).get("w10"), h2=summ(g[g.half == 2]).get("w10"),
                               exp=summ(g[g.exp]).get("w10"), norm=summ(g[~g.exp]).get("w10"))
    for kind in ("ind", "setup"):
        for iid, g0 in X[X.kind == kind].groupby("id"):  # (phase events are summarised apart, below)
            o = {}
            for sg, nm in ((1, "bull"), (-1, "bear")):
                g = g0[g0.side == sg]
                s = summ(g)
                if s["n"]:
                    a, b = g[g.half == 1], g[g.half == 2]
                    s.update(h1=summ(a).get("w10"), h1n=len(a), h2=summ(b).get("w10"), h2n=len(b),
                             ev1=summ(a).get("ev10"), ev2=summ(b).get("ev10"),
                             exp=summ(g[g.exp]).get("w10"), expn=int(g.exp.sum()), norm=summ(g[~g.exp]).get("w10"))
                    bw = rec["base"][nm]
                    s["edge"] = round(s["w10"] - bw["w10"], 3)
                    # "holds" = better than the no-reason trade in BOTH halves, on 30 or more events in each
                    s["holds"] = bool(len(a) >= 30 and len(b) >= 30 and s["h1"] > bw["h1"] + 0.02 and s["h2"] > bw["h2"] + 0.02
                                      and s["ev1"] > 0 and s["ev2"] > 0)
                o[nm] = s
            rec[kind][iid] = o
    # does the COUNT of indicators say anything: the no-reason trade by the net count at that minute
    for lo, hi in zip(BUCKETS[:-1], BUCKETS[1:]):
        g = base[(base.net > lo) & (base.net <= hi)]
        row = dict(lo=lo, hi=hi)
        for sg, nm in ((1, "call"), (-1, "put")):
            q = g[g.side == sg]
            row[nm] = dict(summ(q), h1=summ(q[q.half == 1]).get("w10"), h2=summ(q[q.half == 2]).get("w10"))
        rec["count"].append(row)
    for c, _ in IND.CATS:
        v = base["c_" + c]
        hi_, lo_ = v.quantile(0.8), v.quantile(0.2)
        o = {}
        for nm, m in (("high", v >= hi_), ("low", v <= lo_)):
            for sg, sn in ((1, "call"), (-1, "put")):
                q = base[m & (base.side == sg)]
                o[f"{nm}_{sn}"] = dict(summ(q), h1=summ(q[q.half == 1]).get("w10"), h2=summ(q[q.half == 2]).get("w10"))
        rec["cats"][c] = dict(o, hi=float(hi_), lo=float(lo_))
    def cell(q):
        return dict(summ(q), h1=summ(q[q.half == 1]).get("w10"), h2=summ(q[q.half == 2]).get("w10"))
    # the phase a minute stands in: the no-reason trade taken WITH the phase's direction (both sides where it has none)
    rec["phase_state"] = {}
    for code, nm in enumerate(PH.PHASES):
        g = base[base.ph == code]
        o = dict(share=round(len(g) / max(1, len(base)), 3))
        if code >= 2:
            o["with"] = cell(g[g.side == g.pdir])
            o["against"] = cell(g[(g.side == -g.pdir) & (g.pdir != 0)])
        else:
            o["call"], o["put"] = cell(g[g.side == 1]), cell(g[g.side == -1])
        rec["phase_state"][nm] = o
    rec["phase_turn"] = {}
    for iid, g0 in X[X.kind == "phase"].groupby("id"):
        rec["phase_turn"][PH.PHASES[int(iid[1:])]] = {nm: dict(cell(g0[g0.side == sg]), base=rec["base"][nm]["w10"]) for sg, nm in ((1, "bull"), (-1, "bear"))}
    rec["scores"] = {}
    for sid, cut in [(x[0], 50.0) for x in PH.SCORES] + [("composite", 30.0)]:
        v = base["s_" + sid]
        rec["scores"][sid] = dict(cut=cut, high_call=cell(base[(v >= cut) & (base.side == 1)]), low_put=cell(base[(v <= -cut) & (base.side == -1)]),
                                  high_put=cell(base[(v >= cut) & (base.side == -1)]), low_call=cell(base[(v <= -cut) & (base.side == 1)]))
    path = os.path.join(config.LEARN_DIR, "indicators.json")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    from apex import fsutil
    fsutil.replace(tmp, path)
    # the readable table
    L = [f"{len(half)} days {half[0]} .. {half[-1]}; events {len(X)}; {time.time() - t0:.0f} s",
         "base (no reason, every 5th minute): " + json.dumps(rec["base"])]
    for kind in ("setup", "ind"):
        L.append(f"\n== {kind} ==  id side n /day w10 l10 w20 dip mfe mae t10 ev10 | h1 h2 | exp norm | holds")
        its = []
        for iid, o in rec[kind].items():
            for nm in ("bull", "bear"):
                s = o.get(nm) or {}
                if s.get("n"):
                    its.append((s["ev10"], iid, nm, s))
        for _, iid, nm, s in sorted(its, key=lambda x: -x[0]):
            L.append(f"{iid:14s} {nm} {s['n']:5d} {s['per_day']:5.1f} {s['w10']:.2f} {s['l10']:.2f} {s['w20']:.2f} {s['dip']:.2f} "
                     f"{s['mfe']:5.1f} {s['mae']:6.1f} {str(s['t10']):>5s} {s['ev10']:+5.2f} | {s['h1']} {s['h2']} | {s['exp']} {s['norm']} | {'HOLDS' if s['holds'] else ''}")
    L.append("\n== net count buckets ==")
    for r in rec["count"]:
        L.append(f"net ({r['lo']},{r['hi']}]  call {r['call']}  put {r['put']}")
    L.append("\n== categories ==")
    for c, o in rec["cats"].items():
        L.append(c + " " + json.dumps(o))
    open(os.path.join(C.OUT, "study.txt"), "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L[:3]))
    print("holds:", [(k, n) for kind in ("setup", "ind") for k, o in rec[kind].items() for n in ("bull", "bear") if (o.get(n) or {}).get("holds")])


if __name__ == "__main__":
    main()
