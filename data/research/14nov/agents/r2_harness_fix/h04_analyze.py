"""r2_harness_fix h04: turn h02's trades into the numbers of the findings (no session is re-run here except the cheap
coordinate tables), and log each finalist's official re-score with arena.record.

    py -3.13 h04_analyze.py            -> h04_rows.csv (every split x day type x finalist x pricing / pool), h04.json
"""
import os, sys, json, glob
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import arena_patch as AP

SPLITS = ("found", "judged", "window")
THEME = "r2_harness_fix"
OUT = {}


def day_list(sp, typ):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DL = {(sp, typ): day_list(sp, typ) for sp in SPLITS for typ in ("normal", "expiry")}


def rows_of(name, T, C, PR=None, extra=None):
    """arena.evaluate's rows (alone + arena.pool with the champion); PR: the idea's champion-priority trades."""
    rows = []
    for sp in SPLITS:
        for typ in ("normal", "expiry"):
            dd = DL[(sp, typ)]
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=name, split=sp, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            if len(Tt) and len(both):
                # (arena.pool's itertuples renames its _p column, so match rows on their content)
                kb = set(zip(both.day, both.i_in.astype(int), both.i_out.astype(int), both.side, both.ret.round(6)))
                kc = list(zip(Ct.day, Ct.i_in.astype(int), Ct.i_out.astype(int), Ct.side, Ct.ret.round(6)))
                ki = list(zip(Tt.day, Tt.i_in.astype(int), Tt.i_out.astype(int), Tt.side, Tt.ret.round(6)))
                disp = Ct[[x not in kb for x in kc]]
                r.update(champ_displaced=len(disp), champ_displaced_ret_sum=round(float(disp.ret.sum()), 1),
                         champ_displaced_per_trade=round(float(disp.ret.mean()), 2) if len(disp) else None,
                         idea_blocked=int(sum(x not in kb for x in ki)))
            if PR is not None:
                Pt = PR[PR.day.isin(dd)] if len(PR) else PR
                bp = pd.concat([Ct, Pt], ignore_index=True) if len(Pt) else Ct
                sp_ = arena.stats(bp, dd)
                r.update(prio_idea_trades=len(Pt), prio_preempted=int((Pt.why == "PREEMPT").sum()) if len(Pt) else 0,
                         prio_idea_per_trade=round(float(Pt.ret.mean()), 2) if len(Pt) else None,
                         prio_day_sum=sp_.get("day_sum", 0), prio_gain=round(sp_.get("day_sum", 0) - sc.get("day_sum", 0), 1), prio_t=sp_.get("t"))
            if extra:
                r.update(extra)
            rows.append(r)
    return pd.DataFrame(rows)


def main():
    C = arena.champion_trades()
    T = pd.read_parquet(os.path.join(HERE, "h02_trades.parquet"))
    PRa = pd.read_parquet(os.path.join(HERE, "h02_priority.parquet"))
    NU = pd.read_parquet(os.path.join(HERE, "h02_nulls.parquet"))
    DR = pd.read_parquet(os.path.join(HERE, "h02_drops.parquet")) if os.path.exists(os.path.join(HERE, "h02_drops.parquet")) else pd.DataFrame()
    info = json.load(open(os.path.join(HERE, "h02.json")))
    gens = [g for g in T.gen.unique() if g != "champion"]

    # 1. the champion cache against the champion re-run now
    ch = T[(T.gen == "champion") & (T["mode"] == "std")]
    k = lambda X: set(zip(X.day, X.i_in.astype(int), X.i_out.astype(int), X.side, X.K.astype(int), X.ret.round(6)))
    Cs = C[C.day.isin(ch.day.unique()) | C.day.isin([d for v in DL.values() for d in v])]
    Cs = Cs[Cs.day.isin([d for v in DL.values() for d in v])]
    a, b = k(Cs), k(ch)
    OUT["champion_cache_check"] = dict(cached=len(Cs), rerun=len(ch), identical=len(a & b), only_cached=len(a - b), only_rerun=len(b - a),
                                       v2_mismatch_days=len(info["v2_mismatch"]))

    # 2. the official re-score (std) and every diagnostic pricing, pooled both ways
    allR = []
    for g in gens:
        PR = PRa[PRa.gen == g]
        for m in ("std", "fixb", "zoh", "pczoh", "bas"):
            Tg = T[(T.gen == g) & (T["mode"] == m)]
            R = rows_of(g, Tg, C, PR=PR if m == "std" else None, extra=dict(mode=m))
            allR.append(R)
            if m == "std":
                arena.record(THEME, f"rescore_{g}", R.drop(columns=["mode"]), note="r2 harness audit: one re-score on the frozen real-IV data (h02, arena.run_day)")
    R = pd.concat(allR, ignore_index=True)

    # 3. the random nulls: pooled gain at the idea's trade count (both pools)
    nrows = []
    for (g, kind, seed), X in NU.groupby(["gen", "kind", "seed"]):
        Xa = X[X.pool == "arena"]; Xp = X[X.pool == "priority"]
        for sp in SPLITS:
            for typ in ("normal", "expiry"):
                dd = DL[(sp, typ)]
                Ct = C[C.day.isin(dd)]; sc = arena.stats(Ct, dd).get("day_sum", 0)
                ta = Xa[Xa.day.isin(dd)]; tp = Xp[Xp.day.isin(dd)]
                sa = arena.stats(ta, dd)
                ba = arena.stats(arena.pool(Ct, ta), dd).get("day_sum", 0) if len(ta) else sc
                bp = arena.stats(pd.concat([Ct, tp]), dd).get("day_sum", 0) if len(tp) else sc
                nrows.append(dict(gen=g, kind=kind, seed=seed, split=sp, days=typ, null_trades=len(ta), null_day_sum=sa.get("day_sum", 0),
                                  null_per_trade=sa.get("per_trade"), null_pooled_gain=round(ba - sc, 1), null_prio_gain=round(bp - sc, 1)))
    NR = pd.DataFrame(nrows)
    NS = NR.groupby(["gen", "kind", "split", "days"]).agg(null_trades=("null_trades", "mean"), null_day_sum=("null_day_sum", "mean"),
                                                         null_pooled_gain=("null_pooled_gain", "mean"), null_pooled_gain_sd=("null_pooled_gain", "std"),
                                                         null_prio_gain=("null_prio_gain", "mean"), null_prio_gain_sd=("null_prio_gain", "std"),
                                                         seeds=("seed", "nunique")).round(1).reset_index()
    NR.to_csv(os.path.join(HERE, "h04_nulls_by_seed.csv"), index=False)
    NS.to_csv(os.path.join(HERE, "h04_nulls.csv"), index=False)
    R.to_csv(os.path.join(HERE, "h04_rows.csv"), index=False)

    # 4. drops (b): per split / day type / generator / reason
    if len(DR):
        OUT["drops"] = DR.groupby(["gen", "split", "typ", "why"]).size().rename("n").reset_index().to_dict("records")

    # 5. the pricing comparison per trade (e): same day, entry second, side
    std = T[T["mode"] == "std"]
    lab = lab1s.meta()

    def f_mom1(r):
        m = lab[r.day]; mi = (int(r.i_in) - 1) // 60
        c = np.asarray(m["c"], float)
        return float(c[mi] - c[mi - 1]) if 1 <= mi < len(c) else np.nan
    std = std.assign(fm1=[f_mom1(r) for r in std.itertuples()])
    std["follow"] = np.sign(std.fm1) * np.where(std.side == "CE", 1, -1) > 0
    std["typ"] = np.where(std.dte == 0, "expiry", "normal")
    cmp = []
    for m in ("zoh", "pczoh", "bas"):
        X = T[T["mode"] == m][["gen", "day", "i_in", "side", "K", "ret", "i_out"]].rename(columns={"ret": "ret_" + m, "K": "K_" + m, "i_out": "out_" + m})
        Y = std.merge(X, on=["gen", "day", "i_in", "side"], how="inner")
        Y["d"] = Y.ret - Y["ret_" + m]
        for (g, typ, fol), Z in Y.groupby(["gen", "typ", "follow"]):
            cmp.append(dict(mode=m, gen=g, typ=typ, follow=bool(fol), n=len(Z), std_minus_mode=round(float(Z.d.mean()), 3),
                            same_K=round(float((Z.K == Z["K_" + m]).mean()), 3), same_exit=round(float((Z.i_out == Z["out_" + m]).mean()), 3)))
        for typ, Z in Y.groupby("typ"):
            cmp.append(dict(mode=m, gen="ALL", typ=typ, follow=None, n=len(Z), std_minus_mode=round(float(Z.d.mean()), 3),
                            same_K=round(float((Z.K == Z["K_" + m]).mean()), 3), same_exit=round(float((Z.i_out == Z["out_" + m]).mean()), 3)))
        for (typ, fol), Z in Y.groupby(["typ", "follow"]):
            cmp.append(dict(mode=m, gen="ALL", typ=typ, follow=bool(fol), n=len(Z), std_minus_mode=round(float(Z.d.mean()), 3),
                            same_K=round(float((Z.K == Z["K_" + m]).mean()), 3), same_exit=round(float((Z.i_out == Z["out_" + m]).mean()), 3)))
    CM = pd.DataFrame(cmp)
    CM.to_csv(os.path.join(HERE, "h04_pricing_cmp.csv"), index=False)

    # 6. coordinates (c, d)
    BT = AP.basis_table()
    dd = sorted({d for v in DL.values() for d in v})
    B = BT.reindex(dd)
    B["diff"] = B.b_meta - B.b_first5
    ks = sorted(lab)
    prev = {d: ks[ks.index(d) - 1] for d in dd if ks.index(d) > 0}
    B["b_prev"] = [lab[prev[d]]["basis"] if d in prev else np.nan for d in dd]
    B["gap_err"] = B.b_meta - B.b_prev                                   # raw gap minus spot gap
    B["em"] = [lab[d].get("em") for d in dd]
    B["gap_err_em"] = B.gap_err / B.em
    B["rec"] = [d in arena.REC for d in dd]
    B.to_csv(os.path.join(HERE, "h04_basis.csv"))
    nr = B[~B.rec]
    OUT["basis_d"] = dict(days=int(len(B)), non_rec=int(len(nr)), sd_diff=round(float(nr["diff"].std()), 1), mean_abs_diff=round(float(nr["diff"].abs().mean()), 1),
                          p95_abs=round(float(nr["diff"].abs().quantile(0.95)), 1), max_abs=round(float(nr["diff"].abs().max()), 1),
                          days_abs_gt_25=int((nr["diff"].abs() > 25).sum()), whole_vs_meta_max=round(float((B.b_whole - B.b_meta).abs().max()), 2))
    OUT["meta_c"] = dict(pc_ph_pl_offset_mean=round(float(B.b_prev.mean()), 1), pc_ph_pl_offset_max=round(float(B.b_prev.max()), 1),
                         pc_ph_pl_offset_min=round(float(B.b_prev.min()), 1),
                         gap_err_mean_abs=round(float(B.gap_err.abs().mean()), 1), gap_err_max_abs=round(float(B.gap_err.abs().max()), 1),
                         gap_err_days_gt_0p1em=int((B.gap_err_em.abs() > 0.1).sum()), gap_err_days_gt_20pts=int((B.gap_err.abs() > 20).sum()),
                         gap_err_em_max=round(float(B.gap_err_em.abs().max()), 2))

    # 6b. the forward the options themselves imply (put-call parity at the strike nearest the forward, minute closes)
    #     against the harness forward: the carry to the weekly expiry plus the basis error
    par = []
    for d in dd:
        if not arena.has_wx(d):
            continue
        G = AP.grids(d)
        if not G:
            continue
        m_ = lab[d]
        c = np.asarray(m_["c"], float) - m_["basis"]                    # the harness forward at each minute close
        ks_ = sorted({int(x.split(":")[1]) for x in G})
        offs = []
        for mi in range(30, 340, 15):
            F = c[mi]
            K = min(ks_, key=lambda k_: abs(k_ - F))
            ce, pe = G.get(f"opt:{K}:call"), G.get(f"opt:{K}:put")
            if ce is None or pe is None or not (np.isfinite(ce[mi]) and np.isfinite(pe[mi])):
                continue
            offs.append(K + ce[mi] - pe[mi] - F)
        if offs:
            par.append(dict(day=d, rec=d in arena.REC, dte=int(m_["dte"]), parity_minus_fwd=float(np.median(offs)), n=len(offs)))
    PA = pd.DataFrame(par)
    PA.to_csv(os.path.join(HERE, "h04_parity.csv"), index=False)
    OUT["parity_forward"] = dict(by_rec=PA.groupby("rec").parity_minus_fwd.describe().round(1).to_dict("index"),
                                 by_dte=PA[~PA.rec].groupby("dte").parity_minus_fwd.agg(["mean", "std", "size"]).round(1).to_dict("index"))

    # 7. the multiple-testing count
    nvar = 0; nrow = 0; by = {}
    for f in glob.glob(os.path.join(arena.AGENTS, "*", "trials.jsonl")):
        th = os.path.basename(os.path.dirname(f))
        n = 0
        for line in open(f, encoding="utf-8"):
            try:
                j = json.loads(line)
            except Exception:
                continue
            n += 1; nrow += len(j.get("rows", []))
        by[th] = n; nvar += n
    from scipy.stats import norm
    rng = np.random.default_rng(1)
    emax = {}
    for Nn in (100, 300, 1000, 3000, nvar):
        emax[int(Nn)] = round(float(np.mean([rng.standard_normal(int(Nn)).max() for _ in range(400)])), 2)
    OUT["multiple_testing"] = dict(variants_logged=nvar, rows_logged=nrow, themes=len(by), by_theme=dict(sorted(by.items(), key=lambda x: -x[1])),
                                   expected_max_t_under_null=emax,
                                   bonferroni_one_sided_5pct={int(Nn): round(float(norm.isf(0.05 / Nn)), 2) for Nn in (30, 100, 300, 1000, 3000, nvar)})

    json.dump(OUT, open(os.path.join(HERE, "h04.json"), "w"), indent=1, default=str)
    cols = ["idea", "mode", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "champ_day_sum", "pooled_gain",
            "champ_displaced", "champ_displaced_ret_sum", "prio_gain", "prio_preempted"]
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_rows", 500):
        print(R[R["mode"] == "std"][[c for c in cols if c in R]].to_string(index=False))
        print(NS.to_string(index=False))
        print(CM[CM.gen == "ALL"].to_string(index=False))
    print(json.dumps({k: v for k, v in OUT.items() if k != "drops"}, indent=1, default=str))


if __name__ == "__main__":
    main()
