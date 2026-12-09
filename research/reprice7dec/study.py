"""7 Dec: does "the option costs more on a return to the same index level" (apex/engine/revisit.py) come before a run?
Every taped day, every minute, the two strikes nearest the index on each side. Rules fixed before any result:
  trade   buy that option at the ASK one second after the minute, follow the BID for 30 minutes
  w10     +10 % of the price paid before -10 %  (1 / 0; None when neither in 30 min)
  ret30   bid after 30 minutes (or at 15:28) against the price paid, %
  mfe     best bid in the 30 minutes against the price paid, %
  episode a side's first HELD minute after 10 minutes without one (so one event is counted once)
  base    the same trade every 10th minute with no reason (nearest strike), and every minute that HAS an earlier visit
          but is not held (what a revisit alone is worth)
    py -3.13 research/reprice7dec/study.py        -> out/findings.parquet, out/study.txt"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd
HOLD = 1800


def label(bid, ask, j, c, i):
    if i + 2 >= bid.shape[0]:
        return None
    e = ask[i + 1, j, c]
    if not (np.isfinite(e) and e > 1):
        return None
    end = min(i + 1 + HOLD, 22380)                       # 15:28
    b = bid[i + 2:end + 1, j, c]
    if len(b) < 60:
        return None
    r = b / e - 1.0
    up, dn = np.flatnonzero(r >= 0.10), np.flatnonzero(r <= -0.10)
    tu, td = (up[0] if len(up) else 10 ** 9), (dn[0] if len(dn) else 10 ** 9)
    w = None if tu == td else (1 if tu < td else 0)
    fin = r[np.isfinite(r)]
    return dict(e=float(e), w10=w, ret30=float(100 * fin[-1]) if len(fin) else np.nan, mfe=float(100 * np.nanmax(r)), mae=float(100 * np.nanmin(r)),
                t10=float(tu) if w == 1 else np.nan)


def one(day):
    try:
        L = load(day)
    except Exception as e:
        return day, None, repr(e)
    if L is None:
        return day, None, "no spot"
    D, spot, bid, ask, (S, F, T, ce, pe, cs, ps) = L
    K = D["K"]
    rows = []
    for m in range(GAPMIN, NB - 3):
        fs = RV.scan(m, S, F, T, K, ce, pe, cs, ps)
        for f in fs:
            lb = label(bid, ask, f["j"], 0 if f["side"] == "CE" else 1, m * 60 + 59)
            if lb:
                rows.append(dict(f, day=day, src="visit", dte0=bool(D["dte0"]), **lb))
        if m % 10 == 0 and np.isfinite(S[m]):
            up, dn = RV.watch(K, S[m], 1)
            for side, js in (("CE", up), ("PE", dn)):
                if js:
                    lb = label(bid, ask, js[0], 0 if side == "CE" else 1, m * 60 + 59)
                    if lb:
                        rows.append(dict(day=day, m=m, side=side, strike=float(K[js[0]]), rank=0, src="base", dte0=bool(D["dte0"]), **lb))
    return day, rows, None


GAPMIN = RV.GAP_MIN


def stat(d):
    n = len(d)
    if not n:
        return "n=0"
    dec = d[d.w10.notna()]
    return "n=%4d  +10%% first %4.1f%%  -10%% first %4.1f%%  neither %4.1f%%  mean 30-min %+5.2f%%  median best %+5.1f%%" % (
        n, 100 * (d.w10 == 1).mean(), 100 * (d.w10 == 0).mean(), 100 * d.w10.isna().mean(), d.ret30.mean(), d.mfe.median())


def episodes(v, cond, gap=10):
    """first minute of each run of cond per (day, side); one row per episode (the strongest strike that minute)."""
    h = v[cond].sort_values(["day", "side", "m", "extra"], ascending=[True, True, True, False]).drop_duplicates(["day", "side", "m"])
    prev = h.groupby(["day", "side"]).m.shift(1)
    return h[(prev.isna()) | (h.m - prev > gap)]


def cell(d):
    return {"n": int(len(d)), "win": float((d.w10 == 1).mean()) if len(d) else None, "lose": float((d.w10 == 0).mean()) if len(d) else None}


def write_record(df, used):
    """the counted record the dashboard prints beside an event: data/learning/premium_hold.json"""
    import json
    from apex import config, fsutil
    v, b = df[df.src == "visit"], df[df.src == "base"]
    rec = {"days": len(used), "from": used[0], "to": used[-1],
           "note": "In-sample; the plain event is no better than no reason. One of 12 forms looked at per side."}
    for side in ("CE", "PE"):
        vs = v[v.side == side]
        rec[side] = {"base": cell(b[b.side == side]), "held": cell(episodes(vs, vs.held)),
                     "strong": cell(episodes(vs, vs.held & (vs.vol >= 2) & (vs.basis >= 2))),
                     "dip": cell(episodes(vs, vs.held & (vs.exc < 0))), "rise": cell(episodes(vs, vs.held & (vs.exc > 0)))}
    path = os.path.join(config.LEARN_DIR, "premium_hold.json")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    fsutil.replace(tmp, path)
    print("record ->", path)


if __name__ == "__main__":
    if "--record-only" in sys.argv:
        df = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
        write_record(df, sorted(df.day.unique()))
        sys.exit(0)
    from multiprocessing import Pool
    days = [d for d in FL.days() if os.path.exists(os.path.join(OUT, f"spot_{d}.npz"))]
    with Pool(4) as p:
        res = p.map(one, days)
    rows = [r for _d, rs, _e in res if rs for r in rs]
    skipped = [(d, e) for d, rs, e in res if rs is None]
    df = pd.DataFrame(rows)
    df.to_parquet(os.path.join(OUT, "findings.parquet"))
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    used = sorted(df.day.unique()); half = used[len(used) // 2]
    P(f"{len(used)} days {used[0]} to {used[-1]}; skipped {skipped}; second half starts {half}")
    v, b = df[df.src == "visit"], df[df.src == "base"]
    for side in ("CE", "PE"):
        P(f"\n===== {side} =====")
        bs, vs = b[b.side == side], v[(v.side == side)]
        P("no reason, every 10th minute        " + stat(bs))
        P("   first half                       " + stat(bs[bs.day < half])); P("   second half                      " + stat(bs[bs.day >= half]))
        P("a revisit, not held (nearest strike) " + stat(vs[(~vs.held) & (vs["rank"] == 0)]))
        P("a revisit, cheaper than fair by the bar " + stat(vs[(vs.extra <= -vs.bar) & (vs["rank"] == 0)]))
        tests = {
            "HELD, episode start": vs.held,
            "HELD + dearer than every earlier visit (>=3)": vs.held & (vs.beats == vs.refs) & (vs.refs >= 3),
            "HELD + extra >= 3": vs.held & (vs.extra >= 3),
            "HELD + extra >= 5": vs.held & (vs.extra >= 5),
            "HELD + extra >= 5 + every visit (>=3)": vs.held & (vs.extra >= 5) & (vs.beats == vs.refs) & (vs.refs >= 3),
            "HELD kind lean": vs.held & (vs.kind == "lean"),
            "HELD kind both": vs.held & (vs.kind == "both"),
            "HELD kind alone": vs.held & (vs.kind == "alone"),
            "HELD + vol part >= 2": vs.held & (vs.vol >= 2),
            "HELD + basis part >= 2 + vol part >= 2": vs.held & (vs.vol >= 2) & (vs.basis >= 2),
            "HELD after a dip (index came back from below)": vs.held & (vs.exc < 0),
            "HELD after a rise (index came back from above)": vs.held & (vs.exc > 0),
        }
        for name, cond in tests.items():
            e = episodes(vs, cond)
            P(f"{name:48s} " + stat(e))
            P(f"{'':6s}halves: " + stat(e[e.day < half])[:34] + " | " + stat(e[e.day >= half])[:34] + f" | normal days {stat(e[~e.dte0])[:34]} | expiry {stat(e[e.dte0])[:34]}")
    open(os.path.join(OUT, "study.txt"), "w", encoding="utf-8").write("\n".join(lines))
    write_record(df, used)
