"""s07: (a) the t28 / lvl family as a filler, book by book and as a family median, pool and preempt;
(b) how many single fillers clear the README bar for admitting a book, per treatment;
(c) WALK-FORWARD: on each day choose the filler from EARLIER days only, apply it that day, add up what it really did.
    WF-A  the single book with the best cumulative difference so far (at least 5 filler trades so far)
    WF-B  the family with the best mean cumulative difference so far; that day's result = the family's median book
    WF-C  the book with the most days-better-minus-days-worse so far (ties: cumulative difference)
Reads diff_pool.csv / diff_pre.csv / ftr_*.csv (s06) and delta_floor.csv (s03).

    py -3.13 -B data/research/16nov/agents/a10_idle/s07_walkforward.py
"""
import os
import random
import statistics

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 300)
EXP = {"2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09"}


def signflip(v, n=20000, seed=7):
    m = statistics.mean(v)
    r = random.Random(seed)
    return sum(1 for _ in range(n) if abs(statistics.mean(x if r.random() < 0.5 else -x for x in v)) >= abs(m) - 1e-12) / n


def line(name, v, days):
    v = list(v)
    print(f"  {name:34} sum {sum(v):+7.1f}  better {sum(x > 1e-9 for x in v):2d} worse {sum(x < -1e-9 for x in v):2d}  without best {sum(v) - max(v):+7.1f}  "
          f"p {signflip(v):.3f} | " + " ".join(f"{d[5:]} {x:+.0f}" for d, x in zip(days, v)))


def main():
    P = pd.read_csv(os.path.join(HERE, "diff_pool.csv"), index_col=0)
    Q = pd.read_csv(os.path.join(HERE, "diff_pre.csv"), index_col=0)
    fam = P["family"].to_dict()
    days = [c for c in P.columns if c != "family"]
    dl = pd.read_csv(os.path.join(HERE, "delta_floor.csv"), index_col=0)
    bad_delta = set(dl[dl.lt52 > 0.02].index)
    ft = {"pool": pd.read_csv(os.path.join(HERE, "ftr_pool.csv")), "pre": pd.read_csv(os.path.join(HERE, "ftr_pre.csv"))}
    print("books that buy below |delta| 0.52 on more than 2 % of their trades (kept out of every proposal):", sorted(bad_delta))

    print("\n(a) THE t28 / lvl FAMILY (spot pullback on normal days, 12-min retest break on expiry days), delta-compliant books only")
    tl = [b for b in P.index if fam[b] in ("t28", "lvl") and b not in bad_delta]
    for nm, M in (("pool", P), ("preempt", Q)):
        X = M.loc[tl, days]
        print(f" {nm}: {len(tl)} books; books with a positive sum {int((X.sum(axis=1) > 0).sum())}; "
              f"books better on at least as many days as worse {int(((X > 1e-9).sum(axis=1) >= (X < -1e-9).sum(axis=1)).sum())}; "
              f"books still positive without their best day {int(((X.sum(axis=1) - X.max(axis=1)) > 0).sum())}")
        line("family MEDIAN book, day by day", X.median(axis=0).tolist(), days)
        line("family MEAN, day by day", X.mean(axis=0).tolist(), days)
        for b in ("lvl_trail_re", "t28_gap", "t28_dur20", "t28_tt8", "t28_mh15", "t28_fill", "lvl_trail_rx_be", "t28_ts"):
            line(b, X.loc[b].tolist(), days)
        s = X.sum(axis=1).sort_values()
        print("   per-book sums:", " ".join(f"{b}:{v:+.0f}" for b, v in s.items()))

    print("\n(b) README bar for admitting a book: >= 10 filler trades on >= 5 days, sum up, days better >= worse, still up without the best day")
    for nm, M in (("pool", P), ("pre", Q)):
        f = ft[nm].groupby("book").agg(n=("n", "sum"), d=("day", "nunique"))
        X = M[days]
        ok = [b for b in X.index if b in f.index and f.loc[b, "n"] >= 10 and f.loc[b, "d"] >= 5 and X.loc[b].sum() > 0
              and (X.loc[b] > 1e-9).sum() >= (X.loc[b] < -1e-9).sum() and X.loc[b].sum() - X.loc[b].max() > 0]
        print(f" {nm}: {len(ok)} of {len(X)} books clear it: " + ", ".join(f"{b}{'*' if b in bad_delta else ''}({X.loc[b].sum():+.0f})" for b in sorted(ok, key=lambda b: -X.loc[b].sum())))
    print("   (* = buys below the delta floor)")

    print("\n(c) WALK-FORWARD selection, from the 4th session on (10 test days). Chosen from earlier days only.")
    for nm, M in (("pool", P), ("pre", Q)):
        X = M[days]
        F = ft[nm]
        for excl_bad in (False, True):
            cand = [b for b in X.index if not (excl_bad and b in bad_delta)]
            outA, outB, outC, pickA, pickB, pickC = [], [], [], [], [], []
            for i, d in enumerate(days):
                if i < 3:
                    continue
                prev = days[:i]
                nprev = F[F.day.isin(prev)].groupby("book").n.sum()
                elig = [b for b in cand if nprev.get(b, 0) >= 5]
                cum = X.loc[elig, prev].sum(axis=1)
                a = cum.idxmax()
                outA.append(X.loc[a, d] if cum.max() > 0 else 0.0)
                pickA.append(a if cum.max() > 0 else "-")
                fm = pd.Series({f: X.loc[[b for b in elig if fam[b] == f], prev].sum(axis=1).mean() for f in sorted({fam[b] for b in elig})})
                fb = fm.idxmax()
                outB.append(X.loc[[b for b in elig if fam[b] == fb], d].median() if fm.max() > 0 else 0.0)
                pickB.append(fb if fm.max() > 0 else "-")
                bw = (X.loc[elig, prev] > 1e-9).sum(axis=1) - (X.loc[elig, prev] < -1e-9).sum(axis=1)
                sc = bw + cum.rank(pct=True) * 0.5
                c = sc.idxmax()
                outC.append(X.loc[c, d])
                pickC.append(c)
            td = days[3:]
            print(f" {nm}{', delta-compliant books only' if excl_bad else ', all books'}:")
            line("WF-A best book so far", outA, td)
            print("       picks:", " ".join(pickA))
            line("WF-B best family so far (median)", outB, td)
            print("       picks:", " ".join(pickB))
            line("WF-C most days-better so far", outC, td)
            print("       picks:", " ".join(pickC))
            for b in ("t28_dur20", "lvl_trail_re"):
                line(f"(for scale) {b} always on", X.loc[b, td].tolist(), td)


if __name__ == "__main__":
    main()
