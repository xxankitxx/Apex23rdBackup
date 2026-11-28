"""Reads f2_* outputs: reproduction, paired control, strict (no back-filled IV) variant, delays, four random nulls,
concentration, P&L parts. Writes f2_summary.json.   py -3.13 f2_analyse.py"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
SPL = ("found", "judged", "window")
C = arena.champion_trades()


def dlist(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DL = {sp: dlist(sp) for sp in SPL}
KEYS = ("trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain")


def st(T, sp):
    dd = DL[sp]
    Tt = T[T.day.isin(dd)] if len(T) else T
    s = arena.stats(Tt, dd)
    Ct = C[C.day.isin(dd)]
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    s["pooled_gain"] = round(arena.stats(both, dd).get("day_sum", 0) - arena.stats(Ct, dd).get("day_sum", 0), 1)
    return {k: s.get(k) for k in KEYS}


def dsum(T, dd):
    if not len(T):
        return pd.Series(0.0, index=dd)
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(dd).fillna(0.0)


def rd(name):
    p = os.path.join(HERE, f"f2_{name}.parquet")
    return pd.read_parquet(p) if os.path.exists(p) else pd.DataFrame(columns=["day", "split", "ret"])


out = {}
I = pd.read_parquet(os.path.join(HERE, "f2_idea_trades.parquet"))
Dd = rd("idea_direct")
k1 = sorted(zip(I.day, I.i_in, I.side, I.ret.round(6))); k2 = sorted(zip(Dd.day, Dd.i_in, Dd.side, Dd.ret.round(6)))
out["direct_equals_evaluate"] = k1 == k2
E = pd.read_csv(os.path.join(HERE, "f2_eval.csv"))
out["eval_rows"] = E[["split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]].to_dict(orient="records")
out["idea"] = {sp: st(I[I.split == sp], sp) for sp in SPL}
CT = rd("ctl")
out["ctl"] = {sp: st(CT[CT.split == sp], sp) for sp in SPL}
pr = {}
for sp in SPL:
    a = dsum(I[I.split == sp], DL[sp]); b = dsum(CT[CT.split == sp], DL[sp])
    x = a - b; sd = x.std(ddof=1)
    J = I[I.split == sp].merge(CT[CT.split == sp], on=["day", "i_in", "side"], how="outer", suffixes=("", "_c"), indicator=True)
    same = J[J._merge == "both"]
    pr[sp] = dict(day_sum_diff=round(float(x.sum()), 1), paired_t=round(float(x.mean() / (sd / np.sqrt(len(x)))), 2) if sd > 0 else None,
                  days_differ=int((x.abs() > 1e-9).sum()), same_entries=int(len(same)),
                  same_strike=int((same.K == same.K_c).sum()) if len(same) else 0,
                  deeper_strike=int((((same.side == "CE") & (same.K < same.K_c)) | ((same.side == "PE") & (same.K > same.K_c))).sum()) if len(same) else 0,
                  shallower_strike=int((((same.side == "CE") & (same.K > same.K_c)) | ((same.side == "PE") & (same.K < same.K_c))).sum()) if len(same) else 0,
                  ret_diff_same_entries=round(float((same.ret - same.ret_c).sum()), 1) if len(same) else 0.0)
out["paired_vs_ctl"] = pr
parts = {}
for nm, T in (("idea", Dd), ("ctl", CT)):
    parts[nm] = {sp: {p: round(float(T[T.split == sp][p].mean()), 2) for p in ("p_delta", "p_gamma", "p_theta", "p_vega", "p_spread")}
                 for sp in SPL if len(T[T.split == sp])}
out["parts"] = parts
S = rd("strict")
out["strict"] = {sp: st(S[S.split == sp], sp) for sp in SPL}
J = Dd.merge(S, on=["day", "i_in", "side"], how="outer", suffixes=("", "_s"), indicator=True)
out["strict_vs_idea"] = dict(only_idea=int((J._merge == "left_only").sum()), only_strict=int((J._merge == "right_only").sum()),
                             both=int((J._merge == "both").sum()), K_differs=int(((J._merge == "both") & (J.K != J.K_s)).sum()))
B = pd.read_parquet(os.path.join(HERE, "f2_bfill_check.parquet"))
B["bfilled"] = B.first_iv_minute > B.dec_minute
out["entry_contract_iv_bfilled"] = dict(n=int(len(B)), bfilled=int(B.bfilled.sum()), ret_of_bfilled=round(float(B[B.bfilled].ret.sum()), 1))
for dname in ("d30", "d120", "r30", "r120"):
    T = rd(dname)
    out[dname] = {sp: st(T[T.split == sp], sp) for sp in SPL}
for kind in ("null_time", "null_tod", "null_coin", "null_side"):
    res = {}
    for sp in SPL:
        rows = []
        for s in SEEDS:
            T = rd(f"{kind}_{s}")
            T = T[T.split == sp] if len(T) else T
            r = st(T, sp); r["seed"] = s
            rows.append(r)
        R = pd.DataFrame(rows)
        res[sp] = dict(seeds=R.to_dict(orient="records"), trades_mean=round(float(R.trades.mean()), 1),
                       per_trade_mean=round(float(R.per_trade.mean()), 2), per_trade_sd=round(float(R.per_trade.std(ddof=1)), 2),
                       day_sum_mean=round(float(R.day_sum.mean()), 1), day_sum_sd=round(float(R.day_sum.std(ddof=1)), 1),
                       day_sum_max=round(float(R.day_sum.max()), 1), pooled_gain_mean=round(float(R.pooled_gain.mean()), 1))
    out[kind] = res
FJ = I[I.split.isin(["found", "judged"])]
tot = out["idea"]["found"]["day_sum"] + out["idea"]["judged"]["day_sum"]
top5 = FJ.nlargest(5, "ret")
out["top5_trades"] = top5[["day", "split", "tag", "side", "K", "ret"]].to_dict(orient="records")
out["top5_trade_share_pct"] = round(100 * float(top5.ret.sum()) / tot, 1) if tot else None
rest = FJ.drop(top5.index)
ex = sum(float(dsum(rest[rest.split == sp], DL[sp]).sum()) for sp in ("found", "judged"))
out["fj_day_sum"] = round(tot, 1); out["fj_ex_top5_day_sum"] = round(ex, 1)
out["top5_share_by_removal_pct"] = round(100 * (tot - ex) / tot, 1) if tot else None
by = {}
for sp in SPL:
    T = I[I.split == sp]
    by[sp] = {g: dict(n=int(len(x)), ret_sum=round(float(x.ret.sum()), 1)) for g, x in T.groupby("tag")}
out["by_tag"] = by
hr = {}
for sp in SPL:
    T = I[I.split == sp]
    hr[sp] = {int(h): dict(n=int(len(x)), mean=round(float(x.ret.mean()), 2)) for h, x in T.groupby((T.i_in - 1) // 3600)}
out["by_hour"] = hr
json.dump(out, open(os.path.join(HERE, "f2_summary.json"), "w"), indent=1, default=str)
for k, v in out.items():
    if k.startswith("null"):
        print(k, {sp: {x: v[sp][x] for x in ("trades_mean", "per_trade_mean", "per_trade_sd", "day_sum_mean", "day_sum_sd", "day_sum_max")} for sp in v})
    else:
        print(k, json.dumps(v, default=str)[:1200])
