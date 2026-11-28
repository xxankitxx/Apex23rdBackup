"""s14: the rules the main session has ALREADY written into the register today (R-021 ... R-031), red-teamed.

  1  each rule as a veto / admission on the 13 discovery sessions: what it refuses of c20_9y's own trades, the shuffle
     p, the account effect on today's pool; and where that sits in the chance distribution of s08
  2  would the rule give the SAME verdict live as in the replay? Matched live / replay trades of 9, 11, 12, 13 Nov
"""
import json, os, sys
import numpy as np
import pandas as pd
import rt, rt2
import lab
from apex.engine import rules

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
reg = rules.register_rules()
RID = [r for r in ("R-021", "R-022", "R-023", "R-024", "R-025", "R-026", "R-027", "R-028", "R-029", "R-030", "R-031") if r in reg]
for r in RID:
    x = reg[r]
    print(r, "|", {k: x[k] for k in ("factor", "op", "line", "allow_all", "block_any") if x.get(k) is not None})


def verdict(rid, w):
    """True = the rule ALLOWS the entry."""
    w2 = dict(w or {}, **rules.derived(w or {}))
    return rules.generic(reg[rid], w2) is None


B = lab.books_by_day()
S = rt2.Space()
df = S.df
tr = {(d, b, t["t_in"]): t for d in B for b in lab.LIVE_POOL for t in B[d][b]["trades"]}
sh = rt.Shuffler(S.y_day, S.y_ret, n_perm=5000, seed=7)
null = pd.read_csv("null_shuffle.csv")
T = pd.read_parquet("scan_real.parquet")
print("\n1. each register rule as a VETO on today's five-book pool, 13 discovery sessions")
rows = []
for rid in RID:
    if rid == "R-029":
        continue
    blk = np.array([not verdict(rid, tr[(r.day, r.book, r.t_in)].get("weather_trig")) for r in df.itertuples()])
    y = df.book.to_numpy() == "c20_9y"
    m9 = blk[y]
    res = rt.sim(S.arr, blk)
    v = np.array([res[d] for d in S.days]) - S.base_vec
    k = int(m9.sum())
    rows.append({"rule": rid, "blocks_9y": k, "days": int(pd.Series(S.y_day[m9]).nunique()), "blk_sum": round(float(S.y_ret[m9].sum()), 1), "blk_wins": int(S.y_win[m9].sum()),
                 "p_shuffle": round(sh.p(m9), 4) if k else None, "acc_diff": round(float(v.sum()), 1), "better": int((v > 1e-9).sum()), "worse": int((v < -1e-9).sum()),
                 "wo_best": round(float(v.sum() - v.max()), 1), "normal_days": round(float(sum(v[i] for i, d in enumerate(S.days) if d not in lab.EXPIRY)), 1),
                 "wo_16nov": round(float(v.sum() - v[-1]), 1),
                 "chance_redeals_with_a_better_veto": round(float((null["max"] >= v.sum()).mean()), 3),
                 "real_scan_conditions_better": int((T.acc_sum_diff >= v.sum()).sum())})
print(pd.DataFrame(rows).to_string(index=False))
print("   (chance_redeals_with_a_better_veto: share of the s08 re-deals, where no item knows anything, in which the single-item search finds a veto that raises the account by at least as much)")

print("\n2. the same verdict live as in the replay? matched trades of 9, 11, 12, 13 Nov (same book, same contract, triggers within 5 s)")
ROOT = r"D:\ApexOptions"
DAYS = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]
assert not set(DAYS) & set(lab.SEALED)
pairs = []
for day in DAYS:
    live = json.load(open(os.path.join(ROOT, "data", "paper", f"{day}.json"), encoding="utf-8"))
    for name, rb in B[day].items():
        lb = live.get(name)
        if not isinstance(lb, dict) or "trades" not in lb or rb.get("family") in ("account", "raw"):
            continue
        lt = [t for t in lb["trades"] if t.get("exit") is not None and t.get("entry") is not None and t.get("t_in") is not None]
        used = set()
        for a in rb["trades"]:
            ta = a.get("trigger_t") or a["t_in"]
            best, bj = None, None
            for j, b in enumerate(lt):
                if j in used or b.get("key") != a.get("key"):
                    continue
                dt = abs(ta - (b.get("trigger_t") or b["t_in"]))
                if dt <= 5.0 and (best is None or dt < best):
                    best, bj = dt, j
            if bj is not None:
                used.add(bj)
                pairs.append((day, name, rb.get("family"), a.get("weather_trig") or {}, lt[bj].get("weather_trig") or {}, best))
    del live
print("   matched pairs:", len(pairs), " of which the trigger second is the same (within 0.5 s):", sum(1 for p in pairs if p[5] <= 0.5))
rows = []
for rid in RID:
    if rid == "R-029":
        continue
    for label, sel in (("all books", lambda p: True), ("c20 family", lambda p: p[2] in ("c20", "c20_twin")), ("lvl + t28 + spot", lambda p: p[2] in ("lvl", "t28", "spot")),
                       ("same second only", lambda p: p[5] <= 0.5)):
        ps = [p for p in pairs if sel(p)]
        if not ps:
            continue
        a = np.array([verdict(rid, p[3]) for p in ps]); b = np.array([verdict(rid, p[4]) for p in ps])
        ref_rep = int((~a).sum())
        rows.append({"rule": rid, "trades": label, "pairs": len(ps), "refused_replay": ref_rep, "refused_live": int((~b).sum()), "same_verdict": round(float((a == b).mean()), 3),
                     "of_replay_refusals_also_refused_live": round(float((~b[~a]).mean()), 3) if ref_rep else None,
                     "of_live_refusals_also_refused_replay": round(float((~a[~b]).mean()), 3) if (~b).sum() else None})
print(pd.DataFrame(rows).to_string(index=False))
