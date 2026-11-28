"""s10: the chance bar for ADMITTING A BOOK behind the live pool.

  A  every shadow book, unconditionally, behind the five pool books: what does the account gain? (the distribution over
     books is what "admit one random book" gives in this stretch)
  B  a random book in a random scenario (one photograph item above or below one of its own values, or a yes/no / text
     value): the brief's admission bar and how often a random pick passes it
  C  the same picks with the scenario flags re-dealt among the book's own trades inside each day (chance: the
     scenario knows nothing; it only thins the book)
  D  how often each of these passes docs/65's sealed bar (sum up, better on at least as many days as worse) on six
     NORMAL days drawn from the nine normal discovery days

    py -3.13 -B s10_books.py A | B <seed> <n> | C <seed> <n>
"""
import itertools, sys, time, os
import numpy as np
import pandas as pd
import rt
import lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
part = sys.argv[1]
B = lab.books_by_day()
DAYS = sorted(B)
NORMAL = [d for d in DAYS if d not in lab.EXPIRY]
SUB6 = list(itertools.combinations(range(len(NORMAL)), 6))
base = lab.account()
bvec = np.array([base[d]["ret_day_pct"] for d in DAYS])
df = lab.trades()
books = sorted(b for b in df[~df.family.isin(["account", "raw"])].book.unique() if b not in lab.LIVE_POOL)


def measure(res, name):
    v = np.array([res[d]["ret_day_pct"] for d in DAYS])
    diff = v - bvec
    taken = [(d, t) for d in DAYS for t in res[d]["trades"] if t["src"] == name]
    nd = len({d for d, _t in taken})
    dn = np.array([diff[DAYS.index(d)] for d in NORMAL])
    p6 = float(np.mean([(dn[list(s)].sum() > 0) and ((dn[list(s)] > 1e-9).sum() >= (dn[list(s)] < -1e-9).sum()) for s in SUB6]))
    s6 = float(np.mean([(dn[list(s)].sum() > 0) and rt.signflip_p(dn[list(s)], two_sided=False) <= 0.05 for s in SUB6]))   # the red team's bar
    r = {"sum_diff": round(float(diff.sum()), 1), "better": int((diff > 1e-9).sum()), "worse": int((diff < -1e-9).sum()),
         "wo_best": round(float(diff.sum() - diff.max()), 1), "taken": len(taken), "taken_days": nd,
         "taken_win": sum(1 for _d, t in taken if t["pnl_rs"] > 0), "normal_diff": round(float(dn.sum()), 1),
         "expiry_diff": round(float(diff.sum() - dn.sum()), 1), "last5_diff": round(float(diff[-5:].sum()), 1), "pass6_doc65": round(p6, 3), "pass6_signflip": round(s6, 3)}
    r["bar"] = bool(r["taken"] >= 10 and r["taken_days"] >= 5 and r["sum_diff"] > 0 and r["better"] >= r["worse"] and r["wo_best"] > 0)
    return r


if part == "A":
    rows = []
    for b in books:
        res = lab.account(members=lab.LIVE_POOL + [b])
        g = df[df.book == b]
        r = {"book": b, "family": g.family.iloc[0], "own_trades": len(g), "own_days": g.day.nunique(), "own_sum_ret": round(float(g.ret_pct.sum()), 1)}
        r.update(measure(res, b))
        rows.append(r)
    A = pd.DataFrame(rows).sort_values("sum_diff", ascending=False).reset_index(drop=True)
    A.to_csv("books_unconditional.csv", index=False)
    print("books tried:", len(A))
    print("account gain from ONE extra book behind the pool, no condition (points over 13 days): quantiles",
          A.sum_diff.quantile([0, .05, .25, .5, .75, .9, .95, .99, 1]).round(1).to_dict())
    print("share of books that raise the account:", round(float((A.sum_diff > 0).mean()), 3), " share passing the brief's admission bar:", round(float(A.bar.mean()), 3),
          " mean chance of passing docs/65's bar on six normal days:", round(float(A.pass6_doc65.mean()), 3), " (one-sided sign-flip p <= 0.05 instead):", round(float(A.pass6_signflip.mean()), 3))
    print("gain on the 9 normal days: median", A.normal_diff.median(), " on the last 5 sessions: median", A.last5_diff.median(), " share > 0 on the last 5:", round(float((A.last5_diff > 0).mean()), 3))
    print("by family:")
    print(A.groupby("family").agg(books=("book", "size"), median_gain=("sum_diff", "median"), best=("sum_diff", "max"), share_up=("sum_diff", lambda s: round(float((s > 0).mean()), 2)),
                                  bar=("bar", "mean"), pass6=("pass6_doc65", "mean")).round(2).to_string())
    print("\nthe 20 best and the controls:")
    print(A.head(20).to_string(index=False))
    print(A[A.book.isin(["random_entry", "futures_only", "premium_momentum", "lvl_trail_re", "t28_fill", "t28_dur20", "t28_gap", "orbfade", "n02_ctl_mr", "spot_dc12_t12", "fade20", "fade60", "fade3x"])].to_string(index=False))
    A["rank"] = np.arange(1, len(A) + 1)
    print("\nrank of the control random_entry:", A[A.book == "random_entry"]["rank"].tolist(), "of", len(A))
    sys.exit(0)

seed, n = int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(100 + seed + (1000 if part == "C" else 0))
wc = [c for c in df.columns if c.startswith("w_") and not rt.is_health(c)]
cnt = df.groupby("book").agg(n=("ret_pct", "size"), days=("day", "nunique"))
elig = [b for b in books if cnt.loc[b, "n"] >= 20 and cnt.loc[b, "days"] >= 6]
by_book = {b: df[df.book == b].reset_index(drop=True) for b in elig}
rows, t0 = [], time.time()
while len(rows) < n and time.time() - t0 < 165:
    b = elig[rng.integers(len(elig))]
    g = by_book[b]
    c = wc[rng.integers(len(wc))]
    s = g[c]
    kind = str(s.dtype)
    if kind in ("bool", "boolean"):
        val = bool(rng.integers(2)); ok = (s.astype("float64") == float(val)).to_numpy(dtype=bool, na_value=False); op = "=="
    elif s.dtype.kind in "fiu":
        v = s.to_numpy(float); u = v[~np.isnan(v)]
        if len(np.unique(u)) < 4:
            continue
        val = float(np.quantile(u, rng.uniform(0.2, 0.8))); op = "<" if rng.integers(2) else ">"
        with np.errstate(invalid="ignore"):
            ok = (v < val) if op == "<" else (v > val)
    else:
        u = pd.unique(s.dropna().astype(object))
        if len(u) < 2:
            continue
        val = str(u[rng.integers(len(u))]); ok = (s.astype(object) == val).to_numpy(dtype=bool, na_value=False); op = "=="
    if ok.sum() < 10 or ok.sum() > 0.9 * len(g):
        continue
    if part == "C":                                   # chance: re-deal the flags among the book's trades inside each day
        ok = ok.copy()
        for d, ix in g.groupby("day").indices.items():
            ok[ix] = rng.permutation(ok[ix])
    flag = dict(zip(g.t_in.tolist(), ok.tolist()))

    def admit(trig, m, t, taken, books_, b=b, flag=flag):
        if m["book"] != b:
            return None
        return None if flag.get(t["t_in"], False) else "scenario"
    res = lab.account(members=lab.LIVE_POOL + [b], admit=admit)
    r = {"book": b, "family": g.family.iloc[0], "col": c, "op": op, "val": val, "admitted_own": int(ok.sum()), "own_trades": len(g)}
    r.update(measure(res, b))
    rows.append(r)
R = pd.DataFrame(rows)
out = f"books_scenario_{part}.csv"
R.to_csv(out, mode="a", header=not os.path.exists(out), index=False)
print(part, "seed", seed, "draws", len(R), "seconds", round(time.time() - t0, 1))
