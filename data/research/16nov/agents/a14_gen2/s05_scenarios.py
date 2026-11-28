"""s05: every distinct charter book in every pre-declared scenario cell (common.SCEN), on the book's OWN trades.
For each (book, cell): trades, days, sum at the engine's LTP fills, sum re-priced at the recorded ask-in / bid-out,
days up and down, the sum without its best day, an EXACT one-sided sign-flip p on the day sums (is the cell positive?),
and a within-day selection p (does the cell do better than the same NUMBER of this book's trades picked at random inside
each day? normal approximation of the without-replacement draw; the finalists get the exact shuffle in s07). Then how
many cells look 'significant' against how many a search of this size throws up by chance, and an early / late split."""
import itertools
import math
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import numpy as np
import pandas as pd

lab = C.lab
OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
df = lab.trades()
d = df[df.family.isin(C.FAM) & ~df.book.isin(C.DUP)].copy().reset_index(drop=True)
d["ret_ab"] = 100.0 * (d.exit_bid - d.entry_ask) / d.entry_ask
KEYS = ["dte", "mins_open", "er_day", "regime", "range_on", "range_vs_strad", "rv_ratio", "rv5", "er30", "pos_dir", "vwap_ext",
        "strad_state", "vix"]
recs = d[["w_" + k for k in KEYS]].to_dict("records")
ws = [{k: (None if (r["w_" + k] is None or r["w_" + k] is pd.NA or (isinstance(r["w_" + k], float) and np.isnan(r["w_" + k])))
           else r["w_" + k]) for k in KEYS} for r in recs]
for name in C.SCEN:
    d["c_" + name] = pd.array([C.in_cell(name, w) for w in ws], dtype="boolean")
d.to_pickle(OUT + r"\o_cells.pkl")
DAYS = sorted(d.day.unique())
EARLY, LATE = DAYS[:7], DAYS[7:]
print("early days", EARLY, "late days", LATE)
print("coverage of each dimension (share of trades with the item present):")
print({dim: round(float(d["c_" + n].notna().mean()), 3) for n, (dim, _) in C.SCEN.items()})
_SG = {}


def signflip_exact(vals):
    """one-sided exact sign-flip p of the mean of the day sums (all 2^n sign patterns)."""
    n = len(vals)
    if n == 0:
        return 1.0
    if n not in _SG:
        _SG[n] = np.array(list(itertools.product((1.0, -1.0), repeat=n)))
    s = _SG[n] @ np.asarray(vals, float)
    return float((s >= sum(vals) - 1e-9).mean())


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))


rows = []
for book, g in d.groupby("book"):
    st = g.groupby("day").ret_pct.agg(["size", "mean", "var"]).fillna(0.0)
    for name, (dim, _) in C.SCEN.items():
        m = g["c_" + name].fillna(False).astype(bool)
        s = g[m]
        if len(s) == 0:
            continue
        ds = s.groupby("day").ret_pct.sum()
        ds_ab = s.groupby("day").ret_ab.sum()
        obs = s.ret_pct.sum()
        cnt = s.groupby("day").size()
        mu = float(sum(cnt[x] * st.loc[x, "mean"] for x in cnt.index))
        var = float(sum(cnt[x] * st.loc[x, "var"] * (st.loc[x, "size"] - cnt[x]) / max(st.loc[x, "size"] - 1, 1) for x in cnt.index))
        p_sel = norm_sf((obs - mu) / math.sqrt(var)) if var > 1e-9 else 1.0
        rows.append({"book": book, "family": g.family.iloc[0], "cell": name, "dim": dim, "n": len(s), "n_book": len(g),
                     "days": len(ds), "sum_ltp": obs, "mean_ltp": s.ret_pct.mean(), "sum_ab": s.ret_ab.sum(),
                     "mean_ab": s.ret_ab.mean(), "win": (s.ret_pct > 0).mean(), "up": int((ds > 0).sum()), "dn": int((ds < 0).sum()),
                     "wo_best": obs - ds.max(), "ab_wo_best": s.ret_ab.sum() - ds_ab.max(),
                     "p_pos": signflip_exact(ds.tolist()), "p_sel": p_sel,
                     "early": s[s.day.isin(EARLY)].ret_pct.sum(), "late": s[s.day.isin(LATE)].ret_pct.sum(),
                     "early_ab": s[s.day.isin(EARLY)].ret_ab.sum(), "late_ab": s[s.day.isin(LATE)].ret_ab.sum(),
                     "n_early": int(s.day.isin(EARLY).sum()), "n_late": int(s.day.isin(LATE).sum())})
t = pd.DataFrame(rows)
t.to_csv(OUT + r"\o_scenarios.csv", index=False)
print("\ncells evaluated:", len(t), " books:", t.book.nunique(), " cells with >= 10 trades on >= 5 days:",
      int(((t.n >= 10) & (t.days >= 5)).sum()))
ok = t[(t.n >= 10) & (t.days >= 5)]
print("of those: p_pos <= 0.05:", int((ok.p_pos <= 0.05).sum()), f"(chance alone: about {0.05 * len(ok):.0f});  "
      "p_sel <= 0.05:", int((ok.p_sel <= 0.05).sum()), f"(chance: about {0.05 * len(ok):.0f});  both:",
      int(((ok.p_pos <= 0.05) & (ok.p_sel <= 0.05)).sum()))
print("mirror image, cells that look significantly BAD: p_pos >= 0.95:", int((ok.p_pos >= 0.95).sum()), " p_sel >= 0.95:",
      int((ok.p_sel >= 0.95).sum()), " both:", int(((ok.p_pos >= 0.95) & (ok.p_sel >= 0.95)).sum()))
cols = ["book", "cell", "n", "days", "sum_ltp", "mean_ltp", "sum_ab", "mean_ab", "win", "up", "dn", "wo_best", "ab_wo_best", "p_pos",
        "p_sel", "early", "late", "early_ab", "late_ab"]
cand = ok[(ok.sum_ab > 0) & (ok.ab_wo_best > 0) & (ok.up >= 2 * ok.dn) & (ok.mean_ab >= 0.3)].sort_values("p_pos")
print("\nCANDIDATE cells (>= 10 trades, >= 5 days, ask-bid sum positive also without the best day, days up >= 2 x days down, "
      "mean ask-bid >= 0.3 % a trade):", len(cand))
print(cand[cols].round(3).to_string(index=False))
cand.to_csv(OUT + r"\o_candidates.csv", index=False)
# early -> late persistence: among cells with >= 8 trades in each half, does the early half say anything about the late half?
h = t[(t.n_early >= 8) & (t.n_late >= 8)]
e, l = h.early_ab / h.n_early, h.late_ab / h.n_late
print(f"\npersistence across halves ({len(h)} cells with >= 8 trades in each half): corr of mean ask-bid return early vs late "
      f"{np.corrcoef(e, l)[0, 1]:+.3f};  early>0 -> late>0 in {int(((e > 0) & (l > 0)).sum())} of {int((e > 0).sum())};  "
      f"early<=0 -> late>0 in {int(((e <= 0) & (l > 0)).sum())} of {int((e <= 0).sum())}")
top = h.assign(e=e, l=l).sort_values("e", ascending=False).head(20)
print("the 20 best cells of the EARLY half and what they did in the LATE half (mean ask-bid % a trade):")
print(top[["book", "cell", "n_early", "e", "n_late", "l"]].round(2).to_string(index=False))
print(f"   their late mean of means {top.l.mean():+.2f} (all cells' late mean of means {l.mean():+.2f})")
# the same persistence question for whole BOOKS (no scenario)
bk = d.groupby("book").apply(lambda g: pd.Series({"n_e": int(g.day.isin(EARLY).sum()), "n_l": int(g.day.isin(LATE).sum()),
                                                  "e": g[g.day.isin(EARLY)].ret_ab.mean(), "l": g[g.day.isin(LATE)].ret_ab.mean()}))
bk = bk[(bk.n_e >= 8) & (bk.n_l >= 8)]
print(f"\nwhole books with >= 8 trades in each half: {len(bk)}; corr early vs late mean ask-bid {np.corrcoef(bk.e, bk.l)[0, 1]:+.3f}")
print(bk.round(2).sort_values("e", ascending=False).to_string())
