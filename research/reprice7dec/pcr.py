"""7 Dec (owner: "try testing this in combination with how PCR in option chain was faring. If the change in OI was
encouraging the buying of such a trade, see how it performed").

The premium-held-up events of study.py (out/findings.parquet), each with the option chain's open interest at the minute
it was flagged. Open interest per strike per second is in research/itm5dec/out/opt_<day>.npz (the nearest weekly).

READINGS, WRITTEN BEFORE ANY RESULT (minute m = the event's minute; "near" = the 7 strikes centred on the index;
"chain" = every strike on tape, about 25):
  pcr          put OI / call OI, near strikes
  dpcr15/30    pcr now minus pcr 15 / 30 minutes ago
  net15/30     (put OI added) minus (call OI added) over 15 / 30 minutes, near strikes, as % of near OI
  own15        the flagged option's own OI now against 15 minutes ago, %
A reading SUPPORTS buying a call when (mirror for a put):
  R1 pcr rising 15      dpcr15 > 0        (puts being written faster than calls)
  R2 pcr rising 30      dpcr30 > 0
  R3 net put writing    net15 > +0.5 %    (a real shift, not noise)        against: net15 < -0.5 %
  R4 writers switch     put OI up AND call OI down over 15 min, near        against: the reverse
  R5 pcr level          pcr > 1.0                                           against: pcr < 1.0
  R6 own shorts cover   own15 < -1 %      (the option's own OI falling)     against: own15 > +1 %
  R7 chain pcr rising   dpcr15 on the whole chain > 0
Each is tested on: the plain event (episode start), the narrower form (forward part >= 2 and volatility part >= 2),
and the NO-REASON trade (every 10th minute), to see whether the OI reading or the event does the work.
A cell counts only if it beats its own "against" cell and the no-reason line in BOTH halves of the days, n >= 30 each half.
    py -3.13 research/reprice7dec/pcr.py     -> out/pcr.txt"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd
from study import episodes
ITM = os.path.join(ROOT, "research", "itm5dec", "out")


def oi_minutes(day):
    z = np.load(os.path.join(ITM, f"opt_{day}.npz"))
    K, oi = z["K"].astype(float), z["oi"]
    out = np.full((NB, len(K), 2), np.nan)
    last = np.full((len(K), 2), np.nan)
    for m in range(NB):
        seg = oi[m * 60:m * 60 + 60]
        for i in range(seg.shape[0] - 1, -1, -1):                 # the last packet of the minute per option
            ok = np.isfinite(seg[i]) & ~np.isfinite(out[m])
            out[m][ok] = seg[i][ok]
        miss = ~np.isfinite(out[m])
        out[m][miss] = last[miss]
        last = out[m].copy()
    return K, out


def readings(K, O, m, s, side, strike):
    if m < 30 or not np.isfinite(s):
        return None
    c = int(np.argmin(np.abs(K - s)))
    near = slice(max(0, c - 3), min(len(K), c + 4))
    def tot(mm, sl):
        a = O[mm, sl]
        return float(np.nansum(a[:, 0])), float(np.nansum(a[:, 1]))
    ce0, pe0 = tot(m, near); ce15, pe15 = tot(m - 15, near); ce30, pe30 = tot(m - 30, near)
    if min(ce0, pe0, ce15, pe15, ce30, pe30) <= 0:
        return None
    al = slice(0, len(K))
    cea, pea = tot(m, al); cea15, pea15 = tot(m - 15, al)
    j = np.flatnonzero(K == strike)
    own = np.nan
    if len(j):
        a, b = O[m, j[0], 0 if side == "CE" else 1], O[m - 15, j[0], 0 if side == "CE" else 1]
        if np.isfinite(a) and np.isfinite(b) and b > 0:
            own = 100.0 * (a / b - 1.0)
    return dict(pcr=pe0 / ce0, dpcr15=pe0 / ce0 - pe15 / ce15, dpcr30=pe0 / ce0 - pe30 / ce30,
                net15=100.0 * ((pe0 - pe15) - (ce0 - ce15)) / (ce0 + pe0), net30=100.0 * ((pe0 - pe30) - (ce0 - ce30)) / (ce0 + pe0),
                dce15=ce0 - ce15, dpe15=pe0 - pe15, dce30=ce0 - ce30, dpe30=pe0 - pe30, own15=own,
                dpcr15_all=(pea / cea - pea15 / cea15) if min(cea, cea15) > 0 else np.nan)


def stat(d):
    if not len(d):
        return "n=   0"
    return "n=%4d  +10%% first %4.1f%%  -10%% first %4.1f%%  30-min %+5.1f%%" % (len(d), 100 * (d.w10 == 1).mean(), 100 * (d.w10 == 0).mean(), d.ret30.mean())


if __name__ == "__main__":
    df = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
    v, b = df[df.src == "visit"], df[df.src == "base"].copy()
    ep = episodes(v, v.held).copy(); ep["set"] = "event"
    st = episodes(v, v.held & (v.vol >= 2) & (v.basis >= 2)).copy(); st["set"] = "narrow"
    b["set"] = "base"
    allr = pd.concat([ep, st, b], ignore_index=True)
    feats = {}                                                     # by row label: groupby walks the days in order, allr is
    for day, g in allr.groupby("day"):                             # not in day order (7 Dec: a list here misaligned every row)
        K, O = oi_minutes(day)
        sp = FL._ffill0(np.load(os.path.join(OUT, f"spot_{day}.npz"))["spot"].astype(float))
        for r in g.itertuples():
            s = RV.minute_mean(sp, int(r.m))
            feats[r.Index] = readings(K, O, int(r.m), s, r.side, float(r.strike)) or {}
    F = pd.concat([allr, pd.DataFrame.from_dict(feats, orient="index").reindex(allr.index)], axis=1)
    F = F[F.pcr.notna()]
    sg = np.where(F.side == "CE", 1.0, -1.0)                       # mirror every reading for puts
    R = {
        "R1 pcr rising 15 min": (sg * F.dpcr15 > 0, sg * F.dpcr15 < 0),
        "R2 pcr rising 30 min": (sg * F.dpcr30 > 0, sg * F.dpcr30 < 0),
        "R3 net put writing 15 min (0.5 %)": (sg * F.net15 > 0.5, sg * F.net15 < -0.5),
        "R4 writers switch sides 15 min": ((sg * F.dpe15 > 0) & (sg * F.dce15 < 0), (sg * F.dpe15 < 0) & (sg * F.dce15 > 0)),
        "R4b writers switch sides 30 min": ((sg * F.dpe30 > 0) & (sg * F.dce30 < 0), (sg * F.dpe30 < 0) & (sg * F.dce30 > 0)),
        "R5 pcr level above 1": (sg * (F.pcr - 1.0) > 0, sg * (F.pcr - 1.0) < 0),
        "R6 own option's OI falling (1 %)": (F.own15 < -1.0, F.own15 > 1.0),
        "R7 whole-chain pcr rising 15 min": (sg * F.dpcr15_all > 0, sg * F.dpcr15_all < 0),
    }
    used = sorted(F.day.unique()); half = used[len(used) // 2]
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    P(f"{len(used)} days {used[0]} to {used[-1]}; second half from {half}. 'supports' / 'against' are mirrored for puts.")
    for side in ("CE", "PE", "both"):
        P(f"\n================ {'calls' if side == 'CE' else 'puts' if side == 'PE' else 'calls and puts'} ================")
        for sname in ("base", "event", "narrow"):
            d = F[(F.set == sname) & ((F.side == side) | (side == "both"))]
            P(f"\n--- {dict(base='no reason, every 10th minute', event='premium held up (plain)', narrow='narrower form (forward and volatility both up 2+)')[sname]}:  all  {stat(d)}")
            for name, (sup, ag) in R.items():
                a, c = d[sup.reindex(d.index)], d[ag.reindex(d.index)]
                P(f"  {name:36s} supports {stat(a)} | against {stat(c)}")
                P(f"  {'':36s}   halves  {stat(a[a.day < half])[:33]} / {stat(a[a.day >= half])[:33]} | {stat(c[c.day < half])[:33]} / {stat(c[c.day >= half])[:33]}")
    # the counted record beside the panel's open-interest line: R2 (pcr over 30 minutes) on the plain event
    import json
    from apex import config, fsutil
    path = os.path.join(config.LEARN_DIR, "premium_hold.json")
    try:
        rec = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        rec = {}
    # 7 Dec, owner: support for a call = put OI rising AND call OI falling; for a put the mirror (R4 here, 15 minutes)
    sup, ag = R["R4 writers switch sides 15 min"]
    for side in ("CE", "PE"):
        d = F[(F.set == "event") & (F.side == side)]
        cell = lambda x: {"n": int(len(x)), "win": float((x.w10 == 1).mean()) if len(x) else None, "lose": float((x.w10 == 0).mean()) if len(x) else None}
        rec.setdefault(side, {}).update(oi_sup=cell(d[sup.reindex(d.index)]), oi_ag=cell(d[ag.reindex(d.index)]),
                                        oi_mixed=cell(d[~sup.reindex(d.index) & ~ag.reindex(d.index)]))
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    fsutil.replace(path + ".tmp", path)
    open(os.path.join(OUT, "pcr.txt"), "w", encoding="utf-8").write("\n".join(lines))
