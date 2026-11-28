"""s06: the three scenario hypotheses that make sense for what each signal IS, read from s05's table (no new search):
H1 fades (n02_ctl_mr, n02_relax, n01_ctl_price, n01_absorb) should do better in RANGE conditions than in trend ones.
H2 with-the-move books (n01_ctl_flow, n06_ctl_breadth, s03_recruit, s01_*, futures_only, premium_momentum,
   p02_ctl_mom, n06_lead, v1 grid) should do better in TREND conditions.
H3 short-bracket books should differ on expiry day (gamma) against other days.
Also: is 'range mode on' good for the fade in particular, or for every book (then it is those hours, not the signal)?"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import pandas as pd
import numpy as np

OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t = pd.read_csv(OUT + r"\o_scenarios.csv")
FADE = ["n02_ctl_mr", "n02_relax", "n01_ctl_price", "n01_absorb"]
WITH = ["n01_ctl_flow", "n06_ctl_breadth", "s03_recruit", "s01_transmit", "s01_ctl_cash", "s01_ctl_sfut", "futures_only",
        "premium_momentum", "p02_ctl_mom", "n06_lead", "m1.5_s0.4", "m2.0_s0.5_novol", "n01_release"]
PAIRS = [("rm_on", "rm_off"), ("day_range", "day_trend"), ("rg_quiet", "rg_moving"), ("rs_lt1", "rs_ge1"), ("l30_chop", "l30_trend"),
         ("vol_calm", "vol_expand"), ("rv_low", "rv_high"), ("exp", "nonexp"), ("vwap_agst", "vwap_with"), ("pos_low", "pos_high"),
         ("sd_decay", "sd_other"), ("vix_low", "vix_high")]


def show(books, title):
    print("\n" + title)
    print(f"{'book':18s} {'pair (A | B)':24s} {'nA':>4s} {'daysA':>5s} {'meanA_ab':>8s} {'up/dnA':>7s} {'sumA_ab':>8s} | {'nB':>4s} {'daysB':>5s} "
          f"{'meanB_ab':>8s} {'up/dnB':>7s} {'sumB_ab':>8s} | {'p_sel(A)':>8s} {'A-B early':>9s} {'A-B late':>9s}")
    for b in books:
        for a, c in PAIRS:
            ra, rc = t[(t.book == b) & (t.cell == a)], t[(t.book == b) & (t.cell == c)]
            if ra.empty or rc.empty:
                continue
            ra, rc = ra.iloc[0], rc.iloc[0]
            de = (ra.early_ab / ra.n_early if ra.n_early else np.nan) - (rc.early_ab / rc.n_early if rc.n_early else np.nan)
            dl = (ra.late_ab / ra.n_late if ra.n_late else np.nan) - (rc.late_ab / rc.n_late if rc.n_late else np.nan)
            print(f"{b:18s} {a + ' | ' + c:24s} {ra.n:4d} {ra.days:5d} {ra.mean_ab:+8.2f} {str(ra.up) + '/' + str(ra.dn):>7s} {ra.sum_ab:+8.1f} | "
                  f"{rc.n:4d} {rc.days:5d} {rc.mean_ab:+8.2f} {str(rc.up) + '/' + str(rc.dn):>7s} {rc.sum_ab:+8.1f} | {ra.p_sel:8.3f} {de:+9.2f} {dl:+9.2f}")


show(FADE, "H1 FADES: A = the range-like cell, B = the trend-like cell (mean ask-bid % a trade)")
show(WITH, "H2 WITH-THE-MOVE books: same layout (the hypothesis is B > A on the first five pairs)")
# count: in how many (fade book, range pair) is range better, both halves?
PR = PAIRS[:5]
for grp, name, want in ((FADE, "fades", +1), (WITH, "with-the-move", -1)):
    n = ok = both = 0
    for b in grp:
        for a, c in PR:
            ra, rc = t[(t.book == b) & (t.cell == a)], t[(t.book == b) & (t.cell == c)]
            if ra.empty or rc.empty or ra.iloc[0].n < 10 or rc.iloc[0].n < 10:
                continue
            ra, rc = ra.iloc[0], rc.iloc[0]
            n += 1
            ok += (ra.mean_ab - rc.mean_ab) * want > 0
            if ra.n_early >= 5 and rc.n_early >= 5 and ra.n_late >= 5 and rc.n_late >= 5:
                de = ra.early_ab / ra.n_early - rc.early_ab / rc.n_early
                dl = ra.late_ab / ra.n_late - rc.late_ab / rc.n_late
                both += (de * want > 0) and (dl * want > 0)
    print(f"\n{name}: the hypothesis's sign holds in {ok} of {n} (book, range-pair) comparisons; in BOTH halves in {both}")
# range mode on: every book
print("\nrange mode ON against OFF, every distinct book with >= 10 trades in each (mean ask-bid % a trade):")
r = []
for b in t.book.unique():
    ra, rc = t[(t.book == b) & (t.cell == "rm_on")], t[(t.book == b) & (t.cell == "rm_off")]
    if ra.empty or rc.empty or ra.iloc[0].n < 10 or rc.iloc[0].n < 10:
        continue
    ra, rc = ra.iloc[0], rc.iloc[0]
    r.append({"book": b, "n_on": ra.n, "days_on": ra.days, "mean_on": ra.mean_ab, "updn_on": f"{ra.up}/{ra.dn}", "sum_on": ra.sum_ab,
              "n_off": rc.n, "mean_off": rc.mean_ab, "sum_off": rc.sum_ab, "on_minus_off": ra.mean_ab - rc.mean_ab, "p_sel_on": ra.p_sel})
r = pd.DataFrame(r).sort_values("on_minus_off", ascending=False)
print(r.round(2).to_string(index=False))
print(f"books better with range mode on: {(r.on_minus_off > 0).sum()} of {len(r)}")
print("\nafter 13:30 against earlier, every distinct book with >= 10 late trades:")
r = []
for b in t.book.unique():
    ra = t[(t.book == b) & (t.cell == "t_late")]
    rb = t[(t.book == b) & (t.cell.isin(["t_early", "t_mid"]))]
    if ra.empty or ra.iloc[0].n < 10 or rb.empty:
        continue
    ra = ra.iloc[0]
    r.append({"book": b, "n_late": ra.n, "days": ra.days, "mean_late": ra.mean_ab, "updn": f"{ra.up}/{ra.dn}", "sum_late": ra.sum_ab,
              "wo_best": ra.ab_wo_best, "n_rest": rb.n.sum(), "mean_rest": rb.sum_ab.sum() / rb.n.sum(), "p_sel": ra.p_sel,
              "early_half": ra.early_ab, "late_half": ra.late_ab})
r = pd.DataFrame(r).sort_values("mean_late", ascending=False)
print(r.round(2).to_string(index=False))
