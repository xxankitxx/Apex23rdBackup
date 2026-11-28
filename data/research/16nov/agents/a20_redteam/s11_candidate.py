"""s11: the candidate of docs/65 section 4 against PLACEBOS, on the 13 discovery sessions (in-sample, like its own
numbers). The candidate: st15_c20_9y leads, the four siblings trade on normal days only (R-021), lvl_trail_re fills
while the family is silent, only with the futures on the trade's side of VWAP (R-022), a family trigger takes over.

  1  the candidate, rebuilt with the main session's own simulator (main/sim2.py, read-only import)
  2  the filler slot given to EVERY other shadow book, with the same VWAP rule and without it: where does the chosen
     filler rank, and what does the middle book give?
  3  honest value of "pick the best filler": chosen on the earlier days only, scored on the next day (walk-forward),
     and chosen on the other 12 days, scored on the one left out
  4  the leader slot given to every c20 book and twin
  5  the VWAP rule on the chosen filler's own trades: lab.veto_test's shuffle test
"""
import sys, time, warnings
import numpy as np
import pandas as pd
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab
import sim2
import rt

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
B = lab.books_by_day()
DAYS = sorted(B)
NORMAL = [d for d in DAYS if d not in lab.EXPIRY]
SIB = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]
LEAD, FILL = "st15_c20_9y", "lvl_trail_re"


def admit_main(trig, m, t, taken, books):
    if m["book"] in SIB and (t.get("weather_trig") or {}).get("expiry_day"):
        return "sibling: normal days only"
    return None


def admit_vwap(trig, m, t, taken, books):
    return None if (t.get("weather_trig") or {}).get("vwap_side_with") is True else "futures not on the trade's side of VWAP"


def vec(res):
    return np.array([res[d]["ret_day_pct"] for d in DAYS])


t0 = time.time()
base = vec(lab.account())
main = vec(sim2.run(B, tier1=[LEAD] + SIB, admit1=admit_main))
cand_res = sim2.run(B, tier1=[LEAD] + SIB, tier2=[FILL], admit1=admit_main, admit2=admit_vwap, takeover=True)
cand = vec(cand_res)
print("1. rebuilt with main/sim2.py (seconds", round(time.time() - t0, 1), ")")
print(f"   today's account {base.sum():+.1f}; main family alone {main.sum():+.1f}; candidate {cand.sum():+.1f} (docs/65: +935.5, +1,114.4, +1,509.7)")
for lab_, v, ref in (("leader + R-021 vs today's account", main, base), ("filler + R-022 + take-over vs main family alone", cand, main), ("whole candidate vs today's account", cand, base)):
    d = v - ref
    print(f"   {lab_:48s} sum {d.sum():+7.1f}  better {int((d > 1e-9).sum())} worse {int((d < -1e-9).sum())}  without best day {d.sum() - d.max():+7.1f}  "
          f"normal days {sum(d[i] for i, x in enumerate(DAYS) if x in NORMAL):+7.1f}  expiry days {sum(d[i] for i, x in enumerate(DAYS) if x not in NORMAL):+7.1f}  "
          f"last five {d[-5:].sum():+6.1f}  sign-flip p (two-sided) {rt.signflip_p(d):.4f}")
    print("      by day:", "  ".join(f"{x[5:]} {y:+.0f}" for x, y in zip(DAYS, d)))
ft = [t for d in DAYS for t in cand_res[d]["trades"] if t["src"] == FILL]
print(f"   the filler's trades in the candidate: {len(ft)}, winners {sum(1 for t in ft if t['pnl_rs'] > 0)}, take-overs {sum(r['counts']['takeover'] for r in cand_res.values())}, "
      f"take-overs that could not be priced {sum(r['counts']['takeover_failed'] for r in cand_res.values())}")

# 2. placebo fillers
df = lab.trades()
skip = set(lab.LIVE_POOL) | {LEAD}
books = sorted(b for b in df[~df.family.isin(["account", "raw"])].book.unique() if b not in skip)
fam = df.drop_duplicates("book").set_index("book").family
rows, G = [], {}
for b in books:
    for rule, nm in ((admit_vwap, "vwap"), (None, "always")):
        r = sim2.run(B, tier1=[LEAD] + SIB, tier2=[b], admit1=admit_main, admit2=rule, takeover=True)
        v = vec(r) - main
        G[(b, nm)] = v
        n = sum(1 for d in DAYS for t in r[d]["trades"] if t["src"] == b)
        rows.append({"book": b, "family": fam[b], "rule": nm, "gain": round(float(v.sum()), 1), "better": int((v > 1e-9).sum()), "worse": int((v < -1e-9).sum()),
                     "wo_best": round(float(v.sum() - v.max()), 1), "normal": round(float(sum(v[i] for i, x in enumerate(DAYS) if x in NORMAL)), 1),
                     "last5": round(float(v[-5:].sum()), 1), "taken": n})
P = pd.DataFrame(rows)
P.to_csv("placebo_fillers.csv", index=False)
print("\n2. the filler slot given to every shadow book (", len(books), "books ), gain over the main family alone, seconds", round(time.time() - t0, 1))
for nm in ("vwap", "always"):
    g = P[P.rule == nm].sort_values("gain", ascending=False).reset_index(drop=True)
    rk = int(g.index[g.book == FILL][0]) + 1
    print(f"   rule {nm:6s}: gain quantiles {g.gain.quantile([.05, .25, .5, .75, .9, .95, 1]).round(1).to_dict()}; share of books that raise the account {float((g.gain > 0).mean()):.3f}; "
          f"share better on at least as many days as worse {float((g.better >= g.worse).mean()):.3f}; {FILL} gain {float(g.gain[g.book == FILL].iloc[0]):+.1f}, rank {rk} of {len(g)}")
    print("     normal days only: median gain", g.normal.median(), " last five sessions: median", g.last5.median(), f" {FILL}: normal {float(g.normal[g.book == FILL].iloc[0]):+.1f}, last five {float(g.last5[g.book == FILL].iloc[0]):+.1f}")
    print("     top 12:", [(r.book, r.gain, f"{r.better}/{r.worse}") for r in g.head(12).itertuples()])
    for c in ("random_entry", "futures_only", "premium_momentum"):
        if (g.book == c).any():
            print(f"     control {c}: gain {float(g.gain[g.book == c].iloc[0]):+.1f}, rank {int(g.index[g.book == c][0]) + 1}")
np.savez_compressed("placebo_days.npz", days=np.array(DAYS), books=np.array(books), vwap=np.array([G[(b, "vwap")] for b in books]),
                    always=np.array([G[(b, "always")] for b in books]), base=base, main=main, cand=cand)
w = P.pivot(index="book", columns="rule", values="gain")
print(f"   the VWAP rule against no rule, book by book: helps on {int((w.vwap > w.always).sum())} of {len(w)} books, median change {float((w.vwap - w.always).median()):+.1f}")

# 3. the honest value of choosing the best filler
for nm in ("vwap", "always"):
    M = np.array([G[(b, nm)] for b in books])                 # books x days
    wf = [(i, int(np.argmax(M[:, :i].sum(1)))) for i in range(4, len(DAYS))]
    wf_gain = sum(M[j, i] for i, j in wf)
    med_gain = sum(float(np.median(M[:, i])) for i, _j in wf)
    lo = [(i, int(np.argmax(np.delete(M, i, axis=1).sum(1)))) for i in range(len(DAYS))]
    lo_gain = sum(M[j, i] for i, j in lo)
    best_in = float(M.sum(1).max())
    print(f"\n3. rule {nm}: best filler in-sample {books[int(np.argmax(M.sum(1)))]} {best_in:+.1f} over 13 days.")
    print(f"   walk-forward (best on the earlier days, scored on the next; days 5 to 13): {wf_gain:+.1f}; the middle book on the same days {med_gain:+.1f}; "
          f"the in-sample best on the same days {float(M[int(np.argmax(M.sum(1))), 4:].sum()):+.1f}")
    print("     picks:", [(DAYS[i][5:], books[j], round(float(M[j, i]), 1)) for i, j in wf])
    print(f"   leave-one-day-out (best on the other 12, scored on the day left out): {lo_gain:+.1f} against {best_in:+.1f} in-sample; the middle book {float(np.median(M, axis=0).sum()):+.1f}")

# 4. the leader slot
c20 = sorted(b for b in df[df.family.isin(["c20", "c20_twin"])].book.unique())
rows = []
for b in c20:
    r = sim2.run(B, tier1=[b] + [s for s in SIB if s != b], admit1=admit_main)
    v = vec(r) - base
    rows.append({"leader": b, "gain_vs_today": round(float(v.sum()), 1), "better": int((v > 1e-9).sum()), "worse": int((v < -1e-9).sum()), "wo_best": round(float(v.sum() - v.max()), 1),
                 "normal": round(float(sum(v[i] for i, x in enumerate(DAYS) if x in NORMAL)), 1), "last5": round(float(v[-5:].sum()), 1)})
L = pd.DataFrame(rows).sort_values("gain_vs_today", ascending=False)
L.to_csv("placebo_leaders.csv", index=False)
print("\n4. the leader slot given to every c20 book and twin (siblings on normal days only):")
print(L.to_string(index=False))

# 5. the VWAP rule on the filler's own trades
print("\n5. R-022 on the filler's own trades (lab.veto_test: block when the futures are NOT on the trade's side of VWAP):")
lab.veto_test(lambda r: (r["w_vwap_side_with"] is not True) and not (r["w_vwap_side_with"] == True), books=[FILL])
g = df[df.book == FILL]
print("   own trades by side:", g.groupby(g.w_vwap_side_with.astype("object")).ret_pct.agg(["size", "mean", "sum", lambda s: (s > 0).mean()]).round(2).to_dict("index"))
print("seconds", round(time.time() - t0, 1))
