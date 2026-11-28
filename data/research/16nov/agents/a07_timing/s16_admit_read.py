"""s16: read admit_scan.pkl. 98 shadow books x 5 placements x 5 calendar scenarios = 2,450 ways of adding ONE book
to the live account by the clock and the calendar. (1) how many clear the README bar; (2) the honest question: if
the best one is PICKED on twelve days, what does it do on the thirteenth (leave-one-day-out)."""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
R = pickle.load(open(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.pkl", "rb"))
bt = lab.books_table().set_index("book")
DAYS = lab.DISCOVERY
EXP = sorted(lab.EXPIRY); DBE = ["2026-10-26", "2026-11-06", "2026-11-16"]
FAR = [d for d in DAYS if d not in EXP and d not in DBE]
SC = {"all": DAYS, "expiry": EXP, "normal": DBE + FAR, "before_exp": DBE, "far": FAR}
print("far normal days:", FAR)


def score(rec, days, min_tr=10, min_days=5):
    diff = [rec["diff"][d] for d in days]
    taken = sum(rec["taken"][d] for d in days); tdays = sum(1 for d in days if rec["taken"][d] > 0)
    wins = sum(rec["wins"][d] for d in days)
    s = sum(diff); better = sum(v > 1e-9 for v in diff); worse = sum(v < -1e-9 for v in diff)
    exb = s - max(diff) if diff else 0.0
    ok = taken >= min_tr and tdays >= min_days and s > 0 and better >= worse and exb > 0
    return {"taken": taken, "tdays": tdays, "wins": wins, "sum": round(s, 1), "exbest": round(exb, 1), "better": better, "worse": worse, "ok": ok,
            "own_ret": round(sum(rec["ret_sum"][d] for d in days), 1)}


rows = []
for (b, pl), rec in R.items():
    for sc, days in SC.items():
        r = score(rec, days); r.update(book=b, family=bt.family.get(b), place=pl, scen=sc); rows.append(r)
T = pd.DataFrame(rows)
T.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.csv", index=False)
cols = ["book", "family", "place", "scen", "taken", "tdays", "wins", "own_ret", "sum", "exbest", "better", "worse"]
print("combinations:", len(T), " with at least one taken trade:", int((T.taken > 0).sum()), " account sum up:", int((T["sum"] > 0).sum()), " clear the README admission bar:", int(T.ok.sum()))
print("\ncleared, by placement x scenario (count):"); print(T[T.ok].groupby(["place", "scen"]).size().unstack(fill_value=0).to_string())
print("\nall, by placement x scenario: share of books whose addition RAISES the account's sum");
print((T[T.taken > 0].groupby(["place", "scen"])["sum"].apply(lambda s: round(float((s > 0).mean()), 2))).unstack().to_string())
print("median account change:"); print(T[T.taken > 0].groupby(["place", "scen"])["sum"].median().round(1).unstack().to_string())

B = T[(T.place != "first")]
print("\n== BEHIND the pool: top 25 that clear the bar, by the sum without the best day ==")
print(B[B.ok].sort_values("exbest", ascending=False)[cols].head(25).to_string(index=False))
print("\n== BEHIND the pool, placement 'any', scenario 'all': every family (mean over its books) ==")
A = T[(T.place == "any") & (T.scen == "all")]
print(A.groupby("family").agg(books=("book", "size"), taken=("taken", "mean"), sum_mean=("sum", "mean"), sum_med=("sum", "median"), up=("sum", lambda s: int((s > 0).sum())), cleared=("ok", "sum")).round(1).to_string())
print("\n== BEHIND the pool, 'any' placement, by scenario: families (mean account change) ==")
A = T[(T.place == "any")]
print(A.groupby(["family", "scen"])["sum"].mean().round(1).unstack().to_string())
print("\n== AHEAD of the pool ('first'), scenario all / far: top 10 and bottom 5 ==")
F = T[(T.place == "first") & (T.scen.isin(["all", "far"]))]
print(F.sort_values("sum", ascending=False)[cols].head(10).to_string(index=False)); print(F.sort_values("sum")[cols].head(5).to_string(index=False))

# ── leave one day out: pick on twelve days, apply on the thirteenth ───────────────────────────────────────────────────
print("\n== leave-one-day-out: the best combination by the bar on 12 days, applied to the day left out ==")
keys = [(b, pl, sc) for (b, pl) in R for sc in SC if pl != "first"]
for crit in ("exbest", "sum"):
    tot, picks = 0.0, []
    for d in DAYS:
        best, bk = None, None
        for (b, pl, sc) in keys:
            days = [x for x in SC[sc] if x != d]
            if len(days) < 3:
                continue
            r = score(R[(b, pl)], days, min_tr=10, min_days=min(5, len(days)))
            if r["ok"] and (best is None or r[crit] > best):
                best, bk = r[crit], (b, pl, sc)
        if bk is None:
            picks.append((d, None, 0.0)); continue
        out = R[(bk[0], bk[1])]["diff"][d] if d in SC[bk[2]] else 0.0
        tot += out; picks.append((d, bk, out))
    print(f"criterion {crit}: held-out total {tot:+.1f} % over 13 days; days better {sum(1 for p in picks if p[2] > 1e-9)}, worse {sum(1 for p in picks if p[2] < -1e-9)}")
    for d, bk, out in picks:
        print(f"    {d}: picked {bk} -> {out:+.1f}")
# the same for the TOP 5 picked together is not simulated (books interact); instead: how the in-sample top 20 by exbest do when each is held out of its own days
top = B[B.ok].sort_values("exbest", ascending=False).head(20)
print("\n== the in-sample top 20 (behind the pool): per-day account change ==")
rows = []
for r in top.itertuples():
    rec = R[(r.book, r.place)]
    rows.append({"book": r.book, "place": r.place, "scen": r.scen, **{d[5:]: round(rec["diff"][d], 0) if d in SC[r.scen] else None for d in DAYS}})
print(pd.DataFrame(rows).to_string(index=False))
