"""15 Dec: losers against winners on the Greeks before entry. Writes study.json.  py -3.13 study.py"""
import json, os, pickle, sys
import numpy as np
os.environ.setdefault("APEX_PORT", "8991")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rule3_15dec"))
import r3kit as R
K = R.K; FE = pickle.load(open(os.path.join(HERE, "feat.pkl"), "rb"))
SKIP = ("ret", "book", "day", "side", "t_in", "tod", "hold_min")
NAMES = [k for k in next(iter(FE.values())) if k not in SKIP]
by, _ = R.run(None)
ACC = [(d, x, FE.get((d, x["src"], round(float(x["t_in"]))))) for d in K.DAYS for x in by[d]]
ACC = [(d, x, f) for d, x, f in ACC if f]
H1 = set(K.DAYS[:18])


def split(rows, name):
    """rows: [(day, ret, value)]. terciles by value: n, lost, avg return; plus corr sign in each half."""
    v = np.array([r[2] for r in rows], float); ret = np.array([r[1] for r in rows], float); ok = np.isfinite(v)
    v, ret = v[ok], ret[ok]; days = [r[0] for r, o in zip(rows, ok) if o]
    if len(v) < 30:
        return None
    q1, q2 = np.percentile(v, [33.33, 66.67]); out = {"n": int(len(v)), "cut_low": float(q1), "cut_high": float(q2), "median_losers": float(np.median(v[ret <= 0])), "median_winners": float(np.median(v[ret > 0]))}
    for nm, mk in (("low", v <= q1), ("mid", (v > q1) & (v <= q2)), ("high", v > q2)):
        out[nm] = {"n": int(mk.sum()), "lost": int((ret[mk] <= 0).sum()), "lost_pct": round(100 * float((ret[mk] <= 0).mean()), 1), "avg_ret": round(float(ret[mk].mean()), 2), "big_wins": int((ret[mk] >= 20).sum())}
    h = np.array([d in H1 for d in days])
    rk = lambda a: np.argsort(np.argsort(a)).astype(float)
    for nm, mk in (("first18", h), ("last18", ~h), ("all", np.ones(len(v), bool))):
        out["rank_corr_" + nm] = round(float(np.corrcoef(rk(v[mk]), rk(ret[mk]))[0, 1]), 3) if mk.sum() > 10 else None
        out["lost_gap_" + nm] = round(100 * float((ret[mk & (v > q2)] <= 0).mean() - (ret[mk & (v <= q1)] <= 0).mean()), 1) if (mk & (v > q2)).sum() > 3 and (mk & (v <= q1)).sum() > 3 else None
    return out


out = {"account": {}, "all_books": {}, "by_book": {}, "n_account": len(ACC), "lost_account": sum(x["exit"] <= x["entry"] for _, x, _ in ACC)}
ret_of = lambda x: 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)
for n in NAMES:
    out["account"][n] = split([(d, ret_of(x), f[n]) for d, x, f in ACC], n)
    out["all_books"][n] = split([(k[0], f["ret"], f[n]) for k, f in FE.items()], n)
for b in K.FOUR:
    out["by_book"][b] = {n: split([(d, ret_of(x), f[n]) for d, x, f in ACC if x["src"] == b], n) for n in NAMES}
json.dump(out, open(os.path.join(HERE, "study.json"), "w"), indent=1)
print("account trades with Greeks", len(ACC), "lost", out["lost_account"])
print(f"{'reading':20s} {'med L':>8s} {'med W':>8s} | low: lost% avg big | mid | high | corr all f18 l18 | all-books corr, lost% low/high, avg low/high")
for n in NAMES:
    a = out["account"][n]; g = out["all_books"][n]
    if not a: continue
    print(f"{n:20s} {a['median_losers']:8.2f} {a['median_winners']:8.2f} | {a['low']['lost_pct']:5.1f} {a['low']['avg_ret']:6.2f} {a['low']['big_wins']:2d} | {a['mid']['lost_pct']:5.1f} {a['mid']['avg_ret']:6.2f} {a['mid']['big_wins']:2d} | {a['high']['lost_pct']:5.1f} {a['high']['avg_ret']:6.2f} {a['high']['big_wins']:2d} | {a['rank_corr_all']:6.3f} {a['rank_corr_first18']:6.3f} {a['rank_corr_last18']:6.3f} | {g['rank_corr_all']:6.3f} {g['low']['lost_pct']:5.1f}/{g['high']['lost_pct']:5.1f} {g['low']['avg_ret']:5.2f}/{g['high']['avg_ret']:5.2f}")
