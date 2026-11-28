"""s16: (1) HOLD against YIELD for every t28 / lvl / edge book (medians by family); (2) a cross-check outside the
aspect: does yielding also change the picture for the books other agents look at (fade, spot, orbfade, n02)?;
(3) combinations of the candidate guests in one account."""
import statistics
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, is_expiry, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()
A = r"D:\ApexOptions\data\research\16nov\agents\a12_t28"

print("=== 1. HOLD (s04, the account as it works today) against YIELD (s10), whole book, no gate ===")
h = pd.read_csv(A + r"\s04_pool_blind.csv"); h = h[h["mode"] == "behind"].set_index("book")
y = pd.read_csv(A + r"\s10_yield_blind.csv").set_index("variant")
bt = lab.books_table().set_index("book")
t = pd.DataFrame({"family": bt.loc[y.index, "family"], "hold_diff": h.loc[y.index, "diff"], "hold_better": h.loc[y.index, "better"], "hold_worse": h.loc[y.index, "worse"],
                  "yield_diff": y["diff"], "yield_better": y["better"], "yield_worse": y["worse"], "yield_p": y["p"], "guest_trades": y["g_n"], "guest_sum": y["g_sum"]})
t["gain_from_yielding"] = (t.yield_diff - t.hold_diff).round(1)
print(t.sort_values("yield_diff", ascending=False).to_string())
D46 = ["t28_d46", "t28_core", "t28_core_fill", "t28_all", "t28_d46_fill"]
ok = t[~t.index.isin(D46)]
for fam, g in ok.groupby("family"):
    print(f"{fam}: {len(g)} books; HOLD median {statistics.median(g.hold_diff):+.1f} (books up {int((g.hold_diff > 0).sum())}); "
          f"YIELD median {statistics.median(g.yield_diff):+.1f} (books up {int((g.yield_diff > 0).sum())}); yielding better than holding in {int((g.gain_from_yielding > 0).sum())} of {len(g)}")
print("NOTE: s04 was run before the account's |delta| >= 0.52 rule went into the simulator; the five delta-0.46 books are left out of the medians.")

print("\n=== 2. cross-check on other families (whole book, no gate) ===")
allb = lab.books_table()
others = [b for b in ["fade20", "fade20_sw", "fade3x", "orbfade", "n02_ctl_mr", "spot_dc12_t12", "spot_orb45", "tp_c20_9y", "st15_c20_9y", "thr_sis"] if b in set(allb.book)]
print("books found:", others, "| fade family:", allb[allb.family == "fade"].book.tolist())
rows = []
for b in sorted(set(others + allb[allb.family == "fade"].book.tolist())):
    resh = lab.account(members=lab.LIVE_POOL + [b])
    ch = lab.compare(resh, base, show=False, n_perm=2000)
    res, info = ysim.run([b], base=base)
    r, c = ysim.line(b, res, base, info, n_perm=2000)
    rows.append({"book": b, "hold_diff": ch["sum_diff"], "hold_b/w": f"{ch['better']}/{ch['worse']}", "yield_diff": r["diff"], "yield_b/w": f"{r['better']}/{r['worse']}", "yield_p": r["p"],
                 "g_n": r["g_n"], "g_sum": r["g_sum"], "g_mean": r["g_mean"], "g_cut": r["g_cut"], "unpriced": r["unpriced"]})
print(pd.DataFrame(rows).to_string(index=False))

print("\n=== 3. combinations (yielding guests; first name has priority between guests) ===")
PB = lambda t: t.get("ep_type") == "SPOT-PULLBACK"          # noqa: E731
FIL = lambda t: t.get("ep_type") == "SPOT-RETEST-FILL"      # noqa: E731
EXP = lambda t: is_expiry(t)                                 # noqa: E731
H11, H1330 = 11 * 3600, 13.5 * 3600


def combo(spec):
    """spec: {book: fn(trig, t, w, taken) -> bool}"""
    return lambda trig, t, w, taken, g: spec[g](trig, t, w, taken)


COMBOS = {
    "A  t28_dur20 pullback (normal days)": {"t28_dur20": lambda trig, t, w, taken: PB(t)},
    "B  A + t28_dur20 expiry retest (= the whole book)": {"t28_dur20": lambda trig, t, w, taken: True},
    "C  A + expiry retest 11:00-13:30 only": {"t28_dur20": lambda trig, t, w, taken: PB(t) or (EXP(t) and H11 <= sod(trig) < H1330)},
    "D  A + t28_fill filler": {"t28_dur20": lambda trig, t, w, taken: PB(t), "t28_fill": lambda trig, t, w, taken: FIL(t)},
    "E  B + t28_fill filler": {"t28_dur20": lambda trig, t, w, taken: True, "t28_fill": lambda trig, t, w, taken: FIL(t)},
    "F  lvl_trail_re pullback (normal days)": {"lvl_trail_re": lambda trig, t, w, taken: PB(t)},
    "G  lvl_trail_re whole book": {"lvl_trail_re": lambda trig, t, w, taken: True},
    "H  G + t28_fill filler (about = t28_fill whole)": {"lvl_trail_re": lambda trig, t, w, taken: True, "t28_fill": lambda trig, t, w, taken: FIL(t)},
    "I  t28_tt8 whole book": {"t28_tt8": lambda trig, t, w, taken: True},
}
COLS = ["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "trades", "W", "L", "g_n", "g_days", "g_win", "g_sum", "g_mean", "g_cut", "g_days+", "g_days-", "d_last5", "d_exp", "d_norm"]
rows, det = [], {}
for name, spec in COMBOS.items():
    res, info = ysim.run(list(spec), cond=combo(spec), base=base)
    r, c = ysim.line(name, res, base, info)
    s = lab.summary(res)
    r["sum_xbestday_abs"] = s["sum_without_best_day"]; r["days_up"] = s["days_up"]
    rows.append(r); det[name] = (c, s)
o = pd.DataFrame(rows)
print(o[COLS + ["sum_xbestday_abs", "days_up"]].to_string(index=False))
o.drop(columns=[]).to_csv(A + r"\s16_combos.csv", index=False)
sb = lab.summary(base)
print("live account by day:   " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in sb["by_day"].items()))
for name, (c, s) in det.items():
    print(f"{name[:40]:40s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in s["by_day"].items()))
