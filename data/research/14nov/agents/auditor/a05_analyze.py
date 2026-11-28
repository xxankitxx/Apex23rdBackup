"""auditor a05: read a02's trades and score everything exactly as arena.evaluate does (arena.stats, arena.pool, the
same day lists), with the champion both from the shared cache (what every agent's evaluate uses) and rebuilt fresh in
memory on today's data. Records each variant with arena.record (the cached-champion rows, as evaluate gives)."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
A = pd.read_parquet(os.path.join(HERE, "trades_all.parquet"))
MG = pd.read_parquet(os.path.join(HERE, "merge_all.parquet"))
DC = pd.read_parquet(os.path.join(HERE, "delta_check.parquet"))
NS = A[A["mode"] == "nsig"]
A = A[A["mode"] != "nsig"].copy()
processed = set(NS.day)
CC = arena.champion_trades()                                      # the shared cache, as evaluate uses it
CF = A[(A.gen == "champion") & (A["mode"] == "real")].drop(columns=["gen", "mode", "typ"])   # fresh, today's data
CF_model = A[(A.gen == "champion") & (A["mode"] == "model")].drop(columns=["gen", "mode", "typ"])
CF_fill = A[(A.gen == "champion") & (A["mode"] == "fill")].drop(columns=["gen", "mode", "typ"])


def daylist(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or (arena.has_wx(d) and d in processed)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def rows_for(T, name, C):
    out = []
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            dd = daylist(sp, typ)
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=name, split=sp, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            out.append(r)
    return pd.DataFrame(out)


pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
cols = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
        "champ_day_sum", "pooled_day_sum", "pooled_gain"]
ALLR = {}
for g in ["ce0930", "pe0930", "coin0930", "rand4", "always", "champ_rside", "champ_flip", "champion", "fade20", "fade60", "orbfade"]:
    T = A[(A.gen == g) & (A["mode"] == "real")].drop(columns=["gen", "mode", "typ"])
    Rc = rows_for(T, g, CC)                 # pooled with the cached champion (= arena.evaluate today)
    Rf = rows_for(T, g, CF)                 # pooled with a fresh champion
    Rm = rows_for(A[(A.gen == g) & (A["mode"] == "model")].drop(columns=["gen", "mode", "typ"]), g + "[model]", CF_model)
    Rfl = rows_for(A[(A.gen == g) & (A["mode"] == "fill")].drop(columns=["gen", "mode", "typ"]), g + "[fill]", CF_fill)
    ALLR[g] = (Rc, Rf, Rm, Rfl)
    if os.environ.get("AUD_RECORD"):
        arena.record("auditor", g, Rc, "auditor baseline / reference, harness as is (a02 mirror of evaluate; cached champion for pooling)")

print("=== every generator, harness as is (real-IV where bars exist), pooled with the CACHED champion ===")
print(pd.concat([v[0] for v in ALLR.values()])[cols].to_string(index=False))
print("\n=== pooled gain with the cached champion vs a FRESH champion (rebuilt on today's data) ===")
x = []
for g, (Rc, Rf, Rm, Rfl) in ALLR.items():
    for (a, b) in zip(Rc.itertuples(), Rf.itertuples()):
        x.append(dict(idea=g, split=a.split, days=a.days, champ_cached=a.champ_day_sum, champ_fresh=b.champ_day_sum, champ_tr_cached=a.champ_trades,
                      champ_tr_fresh=b.champ_trades, gain_cached=a.pooled_gain, gain_fresh=b.pooled_gain))
print(pd.DataFrame(x).to_string(index=False))
print("\n=== real-IV vs model pricing (same generator, same days) ===")
y = []
for g, (Rc, Rf, Rm, Rfl) in ALLR.items():
    for (a, b, c) in zip(Rc.itertuples(), Rm.itertuples(), Rfl.itertuples()):
        y.append(dict(idea=g, split=a.split, days=a.days, tr_real=a.trades, pt_real=getattr(a, "per_trade", np.nan), ds_real=getattr(a, "day_sum", np.nan),
                      tr_model=b.trades, pt_model=getattr(b, "per_trade", np.nan), ds_model=getattr(b, "day_sum", np.nan),
                      tr_fill=c.trades, pt_fill=getattr(c, "per_trade", np.nan), ds_fill=getattr(c, "day_sum", np.nan)))
print(pd.DataFrame(y).to_string(index=False))

# trades the real-IV harness drops because the contract was not downloaded (fill mode prices them on the model)
F = A[(A["mode"] == "fill") & (A.price == "fill")]
print("\n=== signals the harness DROPS for a missing contract (13 strikes downloaded a day), priced on the model ===")
print(F.groupby(["gen", "typ"]).ret.agg(["size", "mean", lambda r: (r > 0).mean()]).round(2).to_string())
R_ = A[(A["mode"] == "fill")]
print("all fill-mode trades per gen: share dropped", (R_.groupby("gen").price.apply(lambda p: (p == "fill").mean())).round(3).to_dict())

# exact one-account merge vs arena.pool
print("\n=== arena.pool() approximation vs an exact merged stream (fresh champion, current data) ===")
z = []
for g in MG.gen.unique():
    M = MG[MG.gen == g]
    T = A[(A.gen == g) & (A["mode"] == "real")].drop(columns=["gen", "mode", "typ"])
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            dd = daylist(sp, typ)
            P = arena.pool(CF[CF.day.isin(dd)], T[T.day.isin(dd)])
            z.append(dict(idea=g, split=sp, days=typ, pool_trades=len(P), pool_day_sum=arena.stats(P, dd).get("day_sum"),
                          exact_trades=int(M.day.isin(dd).sum()), exact_day_sum=arena.stats(M[M.day.isin(dd)], dd).get("day_sum")))
print(pd.DataFrame(z).to_string(index=False))

# real-IV delta at the champion's entries
DC["abs_real"] = DC.d_real.abs()
print("\n=== champion entries: |delta| on the real IV (the harness enforces 0.52 on the model IV) ===")
print(DC.groupby("typ").agg(n=("abs_real", "size"), below_052=("abs_real", lambda v: int((v < 0.52).sum())), min_real=("abs_real", "min"),
                            med_real=("abs_real", "median"), iv_ratio_med=("iv_real", lambda v: np.nan)).to_string())
DC["ratio"] = DC.iv_real / DC.iv_model
print(DC.groupby("typ").ratio.describe().round(2).to_string())
json.dump({g: {k: v.to_dict(orient="records") for k, v in zip(("cached", "fresh", "model", "fill"), R)} for g, R in ALLR.items()},
          open(os.path.join(HERE, "a05_results.json"), "w"), default=float)
