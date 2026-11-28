"""s03: every exit twin against its base book, trade by trade, matched on the entry second and the contract.
Base c20_9y: st15_, tp_, pgb_, pm_, fx_, fr_, rx_, lw_ twins. Base c20_9x: c20_9t, c20_9v, c20_9e, c20_9h, c20_9s, c20_9y.
For a matched pair the entry is the same, so the difference in ret_pct is what the exit did.
Unmatched twin trades = trades the twin took that the base did not (freed time, or a different book state);
unmatched base trades = trades the twin did not take."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 500)

df = lab.trades()
df["peak_pct"] = 100.0 * df["peak_pts"] / df["entry"]
df["worst_pct"] = 100.0 * df["worst_pts"] / df["entry"]
TOL = 2.0   # seconds


def match(base, twin):
    """pairs (base row, twin row) with the same day and contract and entry within TOL s; plus the leftovers."""
    b = df[df.book == base].sort_values(["day", "t_in"]).reset_index(drop=True)
    t = df[df.book == twin].sort_values(["day", "t_in"]).reset_index(drop=True)
    used = set()
    pairs = []
    for i, r in b.iterrows():
        c = t[(t.day == r.day) & (t.key == r.key) & ((t.t_in - r.t_in).abs() <= TOL)]
        c = c[~c.index.isin(used)]
        if len(c):
            j = c.index[0]
            used.add(j)
            pairs.append((i, j))
    bi = [i for i, _ in pairs]
    tj = [j for _, j in pairs]
    P = pd.DataFrame({"day": b.loc[bi, "day"].values, "expiry_day": b.loc[bi, "expiry_day"].values, "time_in": b.loc[bi, "time_in"].values,
                      "rr": b.loc[bi, "rr"].values, "entry": b.loc[bi, "entry"].values,
                      "b_ret": b.loc[bi, "ret_pct"].values, "t_ret": t.loc[tj, "ret_pct"].values,
                      "b_reason": b.loc[bi, "reason"].str.replace("COUNCIL ", "").values, "t_reason": t.loc[tj, "reason"].str.replace("COUNCIL ", "").values,
                      "b_hold": b.loc[bi, "hold_s"].values, "t_hold": t.loc[tj, "hold_s"].values,
                      "b_peak": b.loc[bi, "peak_pct"].values, "t_peak": t.loc[tj, "peak_pct"].values})
    P["diff"] = P.t_ret - P.b_ret
    only_b = b[~b.index.isin(bi)]
    only_t = t[~t.index.isin(tj)]
    return P, only_b, only_t


def line(P, only_b, only_t, lab_):
    ch = P[P["diff"].abs() > 0.05]
    lo, wi = ch[ch.b_ret <= 0], ch[ch.b_ret > 0]
    return {"set": lab_, "matched": len(P), "changed": len(ch),
            "base_losers_changed": len(lo), "on_losers": round(lo["diff"].sum(), 1), "losers_better/worse": f"{int((lo['diff'] > 0).sum())}/{int((lo['diff'] < 0).sum())}",
            "base_winners_changed": len(wi), "on_winners": round(wi["diff"].sum(), 1), "winners_better/worse": f"{int((wi['diff'] > 0).sum())}/{int((wi['diff'] < 0).sum())}",
            "matched_net": round(P["diff"].sum(), 1),
            "twin_only_n": len(only_t), "twin_only_sum": round(only_t.ret_pct.sum(), 1), "twin_only_w/l": f"{int((only_t.ret_pct > 0).sum())}/{int((only_t.ret_pct <= 0).sum())}",
            "base_only_n": len(only_b), "base_only_sum": round(only_b.ret_pct.sum(), 1), "base_only_w/l": f"{int((only_b.ret_pct > 0).sum())}/{int((only_b.ret_pct <= 0).sum())}",
            "book_total_diff": round(P["diff"].sum() + only_t.ret_pct.sum() - only_b.ret_pct.sum(), 1)}


def report(base, twin, detail=True):
    P, ob, ot = match(base, twin)
    rows = [line(P, ob, ot, "all")]
    for e, nm in ((True, "expiry"), (False, "normal")):
        rows.append(line(P[P.expiry_day == e], ob[ob.expiry_day == e], ot[ot.expiry_day == e], nm))
    b_all, t_all = df[df.book == base], df[df.book == twin]
    print(f"\n=================== {twin} against {base} ===================")
    print(f"{base}: {len(b_all)} trades, sum {b_all.ret_pct.sum():+.1f} %, winners {int((b_all.ret_pct > 0).sum())}, losers {int((b_all.ret_pct <= 0).sum())}   |   "
          f"{twin}: {len(t_all)} trades, sum {t_all.ret_pct.sum():+.1f} %, winners {int((t_all.ret_pct > 0).sum())}, losers {int((t_all.ret_pct <= 0).sum())}")
    print(pd.DataFrame(rows).T.to_string(header=False))
    if detail:
        ch = P[P["diff"].abs() > 0.05]
        if len(ch):
            print("  matched trades whose result changed:")
            print(ch[["day", "time_in", "rr", "entry", "b_ret", "t_ret", "diff", "b_reason", "t_reason", "b_hold", "t_hold", "b_peak"]].round(1).to_string(index=False))
        if len(ot):
            print("  trades only the twin took:")
            x = ot[["day", "time_in", "rr", "entry", "ret_pct", "reason", "hold_s", "peak_pct"]].copy()
            x["reason"] = x["reason"].str.replace("COUNCIL ", "")
            print(x.round(1).to_string(index=False))
        if len(ob):
            print("  trades only the base took:")
            x = ob[["day", "time_in", "rr", "entry", "ret_pct", "reason", "hold_s", "peak_pct"]].copy()
            x["reason"] = x["reason"].str.replace("COUNCIL ", "")
            print(x.round(1).to_string(index=False))
    # by day
    d = pd.DataFrame({"base": b_all.groupby("day").ret_pct.sum(), "twin": t_all.groupby("day").ret_pct.sum()}).reindex(lab.DISCOVERY).fillna(0.0)
    d["diff"] = d.twin - d.base
    print("  sum of trade % by day (twin - base): " + "  ".join(f"{k[5:]} {v:+.0f}" for k, v in d["diff"].items()),
          f"| days better {int((d['diff'] > 0.05).sum())}, worse {int((d['diff'] < -0.05).sum())}")
    return rows[0]


if __name__ == "__main__":
    summ = []
    for tw in ("st15_c20_9y", "tp_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "lw_c20_9y"):
        r = report("c20_9y", tw)
        r["twin"] = tw; r["base"] = "c20_9y"
        summ.append(r)
    for tw in ("c20_9t", "c20_9v", "c20_9e", "c20_9h", "c20_9s", "c20_9y"):
        r = report("c20_9x", tw)
        r["twin"] = tw; r["base"] = "c20_9x"
        summ.append(r)
    print("\n\n=========== SUMMARY (all days) ===========")
    S = pd.DataFrame(summ)[["twin", "base", "matched", "changed", "base_losers_changed", "on_losers", "base_winners_changed", "on_winners", "matched_net",
                            "twin_only_n", "twin_only_sum", "base_only_n", "base_only_sum", "book_total_diff"]]
    print(S.to_string(index=False))
