"""13 Dec, dealer angle, phase 2, steps A-F on trades_joined.parquet (rules and thresholds fixed in p2_join.py).

    py -3.13 research/oiregime13dec/dealer/p2_test.py   -> p2_rules.csv, p2_describe.csv, printed tables

A  describe: trades / lost / sum ret_pct / mean by state, by book and overall, discovery and held-back apart.
B,C every rule: refused (n, losers, winners, sum), account after the rule; both samples.
D  chance: 10,000 random refusals of the same count within each book: share whose refused sum is <= the rule's
   (i.e. did at least as well for the account); day-bootstrap interval of the refused sum.
E  onset entries: signed move of F after each CALL_SIDE (up) / PUT_SIDE (down) onset against price-only baselines
   at the same minutes (momentum: the sign of the last 30 minutes' move; and the plain drift).
F  anatomy of the 10 biggest held-back losers and winners.
Refusing a trade frees the one-position account for a later trade; that cannot be replayed here.
"""
import numpy as np
import pandas as pd
import lib as L

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 400)
RULES = ["B1_call_side", "B2_pin", "B3_gex_high", "B4_flip_against", "C1_callside_CE", "C2_callside_PE", "C3_strike_ahead",
         "C4_chasing", "C5_clock", "C6_sold_gamma", "C7_gamma_ahead"]


def agg(g):
    return pd.Series(dict(trades=len(g), lost=int(g.lost.sum()), won=int((~g.lost).sum()), sum=g.ret_pct.sum(), mean=g.ret_pct.mean() if len(g) else np.nan))


def describe(j, col, label):
    rows = []
    for sm, d in (("disc", j[j.disc]), ("held", j[~j.disc])):
        for bk, b in [("ALL", d)] + list(d.groupby("book")):
            for v, g in b.groupby(col, dropna=False):
                rows.append(dict(var=label, value=str(v), set=sm, book=bk, **agg(g)))
    return pd.DataFrame(rows)


def rule_row(d, r, sm, n_perm=10000, seed=11):
    ref = d[d[r]]
    keep = d[~d[r]]
    rng = np.random.default_rng(seed)
    sums = np.zeros(n_perm)
    for bk, b in d.groupby("book"):
        k = int(b[r].sum())
        if k == 0:
            continue
        v = b.ret_pct.values
        idx = np.argsort(rng.random((n_perm, len(v))), axis=1)[:, :k]
        sums += v[idx].sum(1)
    p = float((sums <= ref.ret_pct.sum()).mean()) if len(ref) else np.nan
    if len(ref):
        _, lo, hi = L.boot_days(d, lambda q: q[q[r]].ret_pct.sum(), n=2000)
    else:
        lo = hi = np.nan
    return dict(rule=r, set=sm, refused=len(ref), losers_refused=int(ref.lost.sum()), winners_refused=int((~ref.lost).sum()),
                sum_refused=ref.ret_pct.sum(), mean_refused=ref.ret_pct.mean() if len(ref) else np.nan, mean_kept=keep.ret_pct.mean(),
                after_trades=len(keep), after_lost=int(keep.lost.sum()), after_sum=keep.ret_pct.sum(),
                perm_share_as_good=p, refused_sum_lo=lo, refused_sum_hi=hi)


if __name__ == "__main__":
    j = pd.read_parquet(L.HERE + "/trades_joined.parquet")
    j["gex_bucket"] = np.where(j.gex_rel.isna(), "no norm", np.where(j.gex_rel > 1, "high", "low"))
    j["kstar_rel"] = np.where(j.kdist.abs() < 1e-9, "at", np.where(j.kdist > 0, "ahead", "behind"))
    j["kstar_near"] = np.where((j.kdist > 0) & (j.kdist <= 25), "ahead<=25", np.where((j.kdist <= 0) & (j.kdist >= -25), "behind<=25", "far"))
    j["regime_side"] = j.regime + "/" + j.side
    j["cp_sign_rel"] = np.where(j.dir * j.cp_share > 0, "with", "against")
    j["d30_rel"] = np.where(j.d30_zflip.isna(), "early", np.where(j.dir * j.d30_zflip > 0, "money moved with", "money moved against"))
    print("ACCOUNT: ", {sm: agg(d).round(1).to_dict() for sm, d in (("disc", j[j.disc]), ("held", j[~j.disc]))})
    D = pd.concat([describe(j, c, c) for c in ("regime", "regime_side", "flip_rel", "gex_bucket", "kstar_near", "d30_rel", "expiry_day")])
    D.to_csv(L.HERE + "/p2_describe.csv", index=False)
    print("\nA. by state, all books (losers first)")
    a = D[D.book == "ALL"].pivot_table(index=["var", "value"], columns="set", values=["trades", "lost", "sum", "mean"])
    a = a.reindex(columns=[(x, s) for s in ("disc", "held") for x in ("trades", "lost", "sum", "mean")])
    print(a.round(1).to_string())
    print("\nA. regime by book")
    b = D[(D["var"] == "regime") & (D.book != "ALL")].pivot_table(index=["book", "value"], columns="set", values=["trades", "lost", "sum"])
    b = b.reindex(columns=[(x, s) for s in ("disc", "held") for x in ("trades", "lost", "sum")])
    print(b.round(1).to_string())
    print("\nA. flip side by book")
    b = D[(D["var"] == "flip_rel") & (D.book != "ALL")].pivot_table(index=["book", "value"], columns="set", values=["trades", "lost", "sum"])
    print(b.reindex(columns=[(x, s) for s in ("disc", "held") for x in ("trades", "lost", "sum")]).round(1).to_string())
    R = pd.DataFrame([rule_row(d, r, sm) for r in RULES for sm, d in (("disc", j[j.disc]), ("held", j[~j.disc]))])
    R.to_csv(L.HERE + "/p2_rules.csv", index=False)
    print("\nB, C, D. rules")
    print(R.round(3).to_string(index=False))
    # E. onsets
    s = pd.read_parquet(L.HERE + "/state.parquet", columns=["day", "minute", "F", "move_15", "move_30", "move_60", "expiry_day"])
    s["past30"] = s.F - s.groupby("day").F.shift(30)
    e = pd.read_csv(L.HERE + "/episodes.csv")
    e = e[e.regime.isin(["CALL_SIDE", "PUT_SIDE"])].merge(s, left_on=["day", "onset_min"], right_on=["day", "minute"])
    e["dir"] = np.where(e.regime == "CALL_SIDE", 1, -1)
    print("\nE. move of F after an onset, signed in the regime's direction (CALL_SIDE up, PUT_SIDE down), points")
    rows = []
    for sm in ("disc", "held"):
        for reg in ("CALL_SIDE", "PUT_SIDE", "both"):
            g = e[(e.set == sm) & ((e.regime == reg) | (reg == "both"))]
            r = dict(set=sm, regime=reg, onsets=len(g), days=g.day.nunique())
            for h in (15, 30, 60):
                v = (g.dir * g[f"move_{h}"]).dropna()
                r[f"n{h}"] = len(v)
                r[f"mean{h}"] = v.mean()
                r[f"up{h}"] = int((v > 0).sum())
                dm = (g.dir * g[f"move_{h}"]).groupby(g.day).mean().dropna()
                r[f"days_pos{h}"] = f"{int((dm > 0).sum())}/{len(dm)}"
                mom = (np.sign(g.past30) * g[f"move_{h}"]).dropna()          # price-only: follow the last 30 minutes
                r[f"momentum{h}"] = mom.mean()
                r[f"drift{h}"] = g[f"move_{h}"].mean()                       # price-only: plain move at the same minutes
            rows.append(r)
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    print("share of onsets where the regime's direction equals the sign of the last 30 minutes' move:",
          {sm: round(float((np.sign(g.past30) == g.dir).mean()), 2) for sm, g in e.groupby("set")})
    # F. anatomy
    h = j[~j.disc].sort_values("ret_pct")
    cols = ["day", "book", "side", "minute", "ret_pct", "regime", "regime_30ago", "z_flip", "d30_zflip", "cp_share", "d30_cp", "d30_F",
            "gex_rel", "kstar", "kdist", "wstar_share", "ahead_A", "sess_left"]
    print("\nF. ten biggest held-back losers"); print(h.head(10)[cols].round(3).to_string(index=False))
    print("\nF. ten biggest held-back winners"); print(h.tail(10)[::-1][cols].round(3).to_string(index=False))
    for nm, g in (("10 losers", h.head(10)), ("10 winners", h.tail(10)), ("all held-back", h)):
        print(nm, "flagged by rule:", {r: int(g[r].sum()) for r in RULES})
