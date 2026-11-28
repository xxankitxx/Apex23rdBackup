"""s04: the replay against the LIVE record of the same day, trade by trade and photograph item by item, on the four
discovery sessions that have both (9, 11, 12, 13 Nov; none is sealed). A trade is matched when the same book bought
the same contract with trigger times at most 5 s apart. Writes parity_items.csv, parity_books.csv."""
import json, os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 700); pd.set_option("display.max_columns", 60)
ROOT = r"D:\ApexOptions"
DAYS = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]
assert not set(DAYS) & set(lab.SEALED)
B = lab.books_by_day()
bt = lab.books_table().set_index("book")


def closed(trs):
    return [t for t in trs or [] if t.get("exit") is not None and t.get("entry") is not None and t.get("t_in") is not None]


pairs, bookrows, dayrows = [], [], []
for day in DAYS:
    live = json.load(open(os.path.join(ROOT, "data", "paper", f"{day}.json"), encoding="utf-8"))
    for name, rb in B[day].items():
        lb = live.get(name)
        if not isinstance(lb, dict) or "trades" not in lb:
            lt = None
        else:
            lt = closed(lb["trades"])
        rt = closed(rb["trades"])
        fam = rb.get("family")
        if lt is None:
            bookrows.append({"day": day, "book": name, "family": fam, "live_n": None, "replay_n": len(rt)})
            continue
        used, m = set(), 0
        for a in rt:
            ta = a.get("trigger_t") or a["t_in"]
            best, bj = None, None
            for j, b in enumerate(lt):
                if j in used or b.get("key") != a.get("key"):
                    continue
                tb = b.get("trigger_t") or b["t_in"]
                dt = abs(ta - tb)
                if dt <= 5.0 and (best is None or dt < best):
                    best, bj = dt, j
            if bj is not None:
                used.add(bj); m += 1
                pairs.append((day, name, fam, a, lt[bj]))
        lr = sum((t.get("ret_pct") or 0) for t in lt); rr = sum((t.get("ret_pct") or 0) for t in rt)
        bookrows.append({"day": day, "book": name, "family": fam, "live_n": len(lt), "replay_n": len(rt), "matched": m,
                         "live_sum_ret": round(lr, 1), "replay_sum_ret": round(rr, 1),
                         "live_capital_pct": round(100 * (lb.get("capital", 1e5) / 1e5 - 1), 2) if lb.get("capital") else None,
                         "replay_capital_pct": round(100 * (rb.get("capital", 1e5) / 1e5 - 1), 2) if rb.get("capital") else None})
    del live
BR = pd.DataFrame(bookrows)
BR.to_csv("parity_books.csv", index=False)
has = BR[BR.live_n.notna()]
print("books in both records, by day:")
print(has.groupby("day").agg(books=("book", "size"), live_trades=("live_n", "sum"), replay_trades=("replay_n", "sum"), matched=("matched", "sum")).to_string())
print("\nby family (all four days):")
print(has.groupby("family").agg(books=("book", "nunique"), live_trades=("live_n", "sum"), replay_trades=("replay_n", "sum"), matched=("matched", "sum")).to_string())
pool = has[has.book.isin(lab.LIVE_POOL + ["conductor"])]
print("\nthe pool books and the live account:")
print(pool[["day", "book", "live_n", "replay_n", "matched", "live_sum_ret", "replay_sum_ret", "live_capital_pct", "replay_capital_pct"]].to_string(index=False))
# the day result of every book, live against replay
d = has.dropna(subset=["live_capital_pct", "replay_capital_pct"]).copy()
d = d[~d.family.isin(["raw"])]
d["diff"] = d.live_capital_pct - d.replay_capital_pct
print("\nday result (capital %), live minus replay, every book with both records: n", len(d))
print(d["diff"].describe(percentiles=[.05, .25, .5, .75, .95]).round(2).to_string())
print("root mean square", round(float(np.sqrt((d["diff"] ** 2).mean())), 2), " median abs", round(float(d["diff"].abs().median()), 2),
      " share within 2 points", round(float((d["diff"].abs() <= 2).mean()), 3), " share over 10 points", round(float((d["diff"].abs() > 10).mean()), 3))
print("correlation of the day result live vs replay", round(float(np.corrcoef(d.live_capital_pct, d.replay_capital_pct)[0, 1]), 3))
for fam, g in d.groupby("family"):
    if len(g) >= 8:
        print(f"  {fam:10s} n {len(g):3d}  rms {np.sqrt((g['diff'] ** 2).mean()):6.2f}  median abs {g['diff'].abs().median():5.2f}  mean {g['diff'].mean():+6.2f}")
print("  per day:", d.groupby("day")["diff"].agg(lambda s: round(float(np.sqrt((s ** 2).mean())), 2)).to_dict())

# matched trades: the outcome
P = pd.DataFrame([{"day": dy, "book": n, "family": f, "ret_replay": a.get("ret_pct"), "ret_live": b.get("ret_pct"),
                   "entry_replay": a.get("entry"), "entry_live": b.get("entry"), "exit_replay": a.get("exit"), "exit_live": b.get("exit"),
                   "hold_replay": a.get("hold_s"), "hold_live": b.get("hold_s"), "reason_replay": a.get("reason"), "reason_live": b.get("reason")}
                  for dy, n, f, a, b in pairs])
print("\nmatched trades", len(P))
P["dret"] = P.ret_live - P.ret_replay
print("ret_pct live minus replay on matched trades:", P.dret.describe(percentiles=[.05, .25, .5, .75, .95]).round(2).to_dict())
print("same sign of the result", round(float(((P.ret_live > 0) == (P.ret_replay > 0)).mean()), 3), " same exit reason", round(float((P.reason_live == P.reason_replay).mean()), 3),
      " same entry price", round(float((P.entry_live == P.entry_replay).mean()), 3), " |d ret| > 5 points", round(float((P.dret.abs() > 5).mean()), 3))
pp = P[P.book.isin(lab.LIVE_POOL)]
print("pool books matched", len(pp), " same sign", round(float(((pp.ret_live > 0) == (pp.ret_replay > 0)).mean()), 3), " same reason", round(float((pp.reason_live == pp.reason_replay).mean()), 3),
      " rms d ret", round(float(np.sqrt((pp.dret ** 2).mean())), 2), " corr", round(float(np.corrcoef(pp.ret_live, pp.ret_replay)[0, 1]), 3))

# matched trades: the photograph, item by item
items = {}
for dy, n, f, a, b in pairs:
    wa, wb = a.get("weather_trig") or {}, b.get("weather_trig") or {}
    for k in set(wa) | set(wb):
        items.setdefault(k, []).append((wa.get(k), wb.get(k), k in wa, k in wb))
rows = []
for k, lst in items.items():
    n = len(lst)
    in_live = sum(1 for x in lst if x[3]); in_rep = sum(1 for x in lst if x[2])
    both = [(x[0], x[1]) for x in lst if x[0] is not None and x[1] is not None]
    r = {"item": k, "pairs": n, "key_in_replay": round(in_rep / n, 3), "key_in_live": round(in_live / n, 3),
         "none_replay": round(sum(1 for x in lst if x[0] is None) / n, 3), "none_live": round(sum(1 for x in lst if x[1] is None) / n, 3),
         "both": len(both)}
    if both:
        a0 = [x[0] for x in both]; b0 = [x[1] for x in both]
        num = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in a0 + b0)
        r["kind"] = "num" if num else "cat"
        r["equal"] = round(sum(1 for x, y in both if x == y) / len(both), 3)
        if num and len(both) >= 20:
            xa, xb = np.asarray(a0, float), np.asarray(b0, float)
            sd = float(np.std(np.concatenate([xa, xb])))
            r["rep_mean"], r["live_mean"] = round(float(xa.mean()), 4), round(float(xb.mean()), 4)
            if sd > 0 and np.std(xa) > 0 and np.std(xb) > 0:
                r["corr"] = round(float(np.corrcoef(xa, xb)[0, 1]), 3)
                r["rank_corr"] = round(float(pd.Series(xa).corr(pd.Series(xb), method="spearman")), 3)
                r["med_abs_diff_sd"] = round(float(np.median(np.abs(xa - xb)) / sd), 3)
                r["bias_sd"] = round(float((xb.mean() - xa.mean()) / sd), 3)
                # would a median threshold put the trade on the same side?
                med = float(np.median(np.concatenate([xa, xb])))
                r["same_side_of_median"] = round(float(((xa > med) == (xb > med)).mean()), 3)
    rows.append(r)
I = pd.DataFrame(rows).sort_values("item")
I.to_csv("parity_items.csv", index=False)
print("\nphotograph items seen on matched trades:", len(I))
print("items the replay has and the live record of 9-13 Nov never had:", sorted(I[(I.key_in_live == 0)].item.tolist()))
print("items the live record had and the replay does not:", sorted(I[(I.key_in_replay == 0)].item.tolist()))
num = I[(I.kind == "num") & I["corr"].notna()].copy()
print("\nnumeric items compared:", len(num))
print("rank correlation live vs replay: quantiles", num.rank_corr.quantile([.05, .1, .25, .5, .75]).round(3).to_dict())
bad = num[(num.rank_corr < 0.8) | (num.same_side_of_median < 0.85)].sort_values("rank_corr")
print("\n== numeric items that do NOT reproduce (rank corr < 0.8 or a median threshold disagrees on > 15 % of trades): ", len(bad))
print(bad[["item", "both", "equal", "corr", "rank_corr", "med_abs_diff_sd", "bias_sd", "same_side_of_median", "rep_mean", "live_mean"]].to_string(index=False))
cat = I[(I.kind == "cat")].sort_values("equal")
print("\n== yes/no and text items: share of matched trades with the SAME value ==")
print(cat[["item", "both", "equal", "none_replay", "none_live"]].to_string(index=False))
mis = I[(I.none_replay - I.none_live).abs() >= 0.15]
print("\n== items missing much more often in one record than the other (>= 15 points) ==")
print(mis[["item", "pairs", "none_replay", "none_live", "key_in_replay", "key_in_live"]].to_string(index=False))
