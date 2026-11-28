"""s15: TWO items joined by AND (the brief allows a veto on at most two photograph items). Honest design, three steps:
  1. find on the FIRST half of the out-of-sample year (pullback trades of the real c20_9x class before the window):
     blocked mean < 0, at least 12 blocked trades, one-sided Welch p <= 0.01 that the blocked are worse than the kept;
  2. read the SECOND half: blocked mean < 0, worse than the kept, p <= 0.05;
  3. only what passes both is then asked of the 13 discovery sessions (c20_9y's normal-day pullbacks).
The count that passes step 2 is compared with what chance alone gives (5 % of the step-1 list)."""
from scipy import stats as ss
from scanlib import nice
from histlib import *

ITEMS2 = ["er_day", "er60", "er30", "dir60", "reversals60", "ma_stack", "ma20_slope", "vwap_ext", "vwap_z", "vwap_side_with", "pos_in_range",
          "pos_dir", "give", "day_move_share", "hh_hl5", "with_share30", "rsi14_1m", "z20", "imp_depth", "imp_with", "imp_age_min",
          "regime_with", "regime_ext_pct", "er5", "mins_open"]
F = hist("c20_9x")
r = F.ret_pct.to_numpy(float)
h = F.half.to_numpy()
conds = []
for it in ITEMS2:
    x = num(F["w_" + it]).to_numpy(float)
    xs = x[np.isfinite(x)]
    u = np.unique(xs)
    with np.errstate(invalid="ignore"):
        if len(u) <= 6:
            for v in u:
                conds.append((it, f'w["{it}"] == {v:g}', x == v, lambda w, it=it, v=v: w.get(it) is not None and float(w[it]) == v))
        else:
            for q in (1 / 3, 2 / 3):
                th = nice(float(np.quantile(xs, q)))
                conds.append((it, f'w["{it}"] < {th:g}', x < th, lambda w, it=it, th=th: w.get(it) is not None and w[it] < th))
                conds.append((it, f'w["{it}"] > {th:g}', x > th, lambda w, it=it, th=th: w.get(it) is not None and w[it] > th))
print("single conditions:", len(conds))


def welch(b, k):
    if len(b) < 3 or len(k) < 3:
        return 1.0
    t, p = ss.ttest_ind(b, k, equal_var=False)
    return p / 2 if t < 0 else 1 - p / 2


sel = []
n_pairs = 0
for a in range(len(conds)):
    for b in range(a + 1, len(conds)):
        if conds[a][0] == conds[b][0]:
            continue
        m = conds[a][2] & conds[b][2]
        n_pairs += 1
        m1, m2 = m & (h == 1), m & (h == 2)
        if m1.sum() < 12 or m2.sum() < 12:
            continue
        b1, k1 = r[m1], r[(h == 1) & ~m]
        if b1.mean() >= 0:
            continue
        p1 = welch(b1, k1)
        if p1 > 0.01:
            continue
        b2, k2 = r[m2], r[(h == 2) & ~m]
        sel.append(dict(a=a, b=b, text=conds[a][1] + " and " + conds[b][1], h1_n=int(m1.sum()), h1_mean=round(b1.mean(), 2), h1_kept=round(k1.mean(), 2), h1_p=round(p1, 4),
                        h2_n=int(m2.sum()), h2_mean=round(b2.mean(), 2), h2_kept=round(k2.mean(), 2), h2_p=round(welch(b2, k2), 4), h2_win=round((b2 > 0).mean(), 2)))
S = pd.DataFrame(sel)
print(f"pairs formed: {n_pairs}; found on half 1 (n>=12 in each half, blocked mean<0, p<=0.01): {len(S)}")
if len(S):
    conf = S[(S.h2_mean < 0) & (S.h2_mean < S.h2_kept) & (S.h2_p <= 0.05)]
    print(f"confirmed on half 2 (blocked mean<0, worse than kept, p<=0.05): {len(conf)}; chance alone would give about {0.05 * len(S):.1f}")
    print("same sign on half 2 (blocked worse than kept):", int((S.h2_mean < S.h2_kept).sum()), "of", len(S), "(chance: half)")
    S.to_csv(os.path.join(HERE, "out_s15_pairs_half1.csv"), index=False)
    print("\nthe half-1 list, best on half 2 first:")
    print(S.sort_values("h2_p").head(25).drop(columns=["a", "b"]).to_string(index=False))
    # step 3: the confirmed ones on the discovery sessions
    df = load()
    y = book(df, "c20_9y")
    yn = y[~y.expiry_day.astype(bool)].reset_index(drop=True)
    recs = []
    for _, row in yn.iterrows():
        w = {}
        for it in ITEMS2:
            c = "w_" + it
            v = row[c] if c in yn.columns else None
            w[it] = None if (v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v))) else float(v)
        recs.append(w)
    rr = yn.ret_pct.to_numpy(float)
    print("\nstep 3, the confirmed pairs on c20_9y's 32 normal-day pullbacks of the discovery sessions (photograph items; er5 is not in the photograph):")
    for _, s in conf.sort_values("h2_p").iterrows():
        fa, fb = conds[int(s.a)][3], conds[int(s.b)][3]
        if "er5" in s.text:
            print(f"   {s.text}: cannot be asked (er5 is not a photograph item)")
            continue
        m = np.array([bool(fa(w) and fb(w)) for w in recs])
        bb = rr[m]
        print(f"   {s.text}: out of sample h1 {s.h1_mean:+.2f} (n {s.h1_n}), h2 {s.h2_mean:+.2f} (n {s.h2_n}) | discovery blocks {int(m.sum())} on {yn.day[m].nunique()} days, "
              f"{int((bb > 0).sum())}W/{int((bb <= 0).sum())}L, sum {bb.sum():+.1f}" + (f", mean {bb.mean():+.2f}" if len(bb) else ""))
