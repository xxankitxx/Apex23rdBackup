"""skeptic check of F2_book_pe, part 2 (reads v1's repro_trades.parquet):
  (a) random null: per expiry day the SAME number of trades and the same (stream, side) mix as the idea, entry seconds
      uniform in the idea's active hours (overall window = min..max signal second of the idea's found+judged trades),
      5 fixed seeds; same exits (champion expiry ladder + the q 0.10 writer-flow exit; dt 0.80 for gk-stream trades).
      Rejection-sampled until the day takes exactly that many trades. A second variant draws each trade inside its own
      stream's window (stricter time-of-day match).
  (b) concentration: share of found+judged day_sum from the 5 best trades.
  (c) truncation look-ahead probe: every traded signal re-generated on a context with all data after the signal
      second blanked (fwd/fs NaN, X rebuilt, M rows > i dropped); it must still fire, and the prefix must agree."""
import os, sys, time, json
OUT = os.path.dirname(os.path.abspath(__file__))
SRC = r"D:\ApexOptions\data\research\14nov\agents\r2_expiry_book"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, SRC)
import numpy as np, pandas as pd
import arena, lab1s
import xlib as L
assert os.path.dirname(L.__file__) == SRC
SEEDS = [11, 23, 37, 51, 79]
T = pd.read_parquet(os.path.join(OUT, "repro_trades.parquet"))
T["sig"] = T.i_in - 1


def split_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


# memoised pricing (same values, computed once per contract per day)
_PM = {}
_orig_price = arena._price


def _price_memo(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PM:
        if len(_PM) > 400:
            _PM.clear()
        _PM[k] = _orig_price(D, K, side, mode)
    return _PM[k]


arena._price = _price_memo

FJ = T[T.split.isin(["found", "judged"])]
LO, HI = int(FJ.sig.min()), int(FJ.sig.max())
TW = {t: (int(g.sig.min()), int(g.sig.max())) for t, g in FJ.groupby("tag")}
print("active window", LO, HI, arena.FL.hm(LO), arena.FL.hm(HI), "per tag", {t: (arena.FL.hm(a), arena.FL.hm(b)) for t, (a, b) in TW.items()}, flush=True)
print("tag counts", FJ.groupby(["split", "tag", "side"]).size().to_dict(), flush=True)


def null_day(ctx, items, rng, per_tag):
    n = len(items)
    best = []
    for _ in range(400):
        perm = rng.permutation(n)
        its = [items[p] for p in perm]
        if per_tag:
            ts = [int(rng.integers(TW[t][0], TW[t][1] + 1)) for t, s in its]
        else:
            ts = [int(x) for x in rng.integers(LO, HI + 1, n)]
        sig = sorted([(ts[k], its[k][1], "null_" + its[k][0], {"dt": 0.80} if its[k][0].startswith("gk") else {}) for k in range(n)], key=lambda s: s[0])
        sig = L.apply_exits(ctx, sig, q=0.10)
        tr = arena.run_day(ctx, sig)
        if len(tr) == n:
            return tr, True
        if len(tr) > len(best):
            best = tr
    return best, False


t0 = time.time()
NULL = {(v, s): [] for v in ("overall", "pertag") for s in SEEDS}
RNG = {(v, s): np.random.default_rng(s * 7919 + (0 if v == "overall" else 1)) for v in ("overall", "pertag") for s in SEEDS}
miss = 0
TRUNC = []
for sp in ("found", "judged", "window"):
    for d in split_days(sp):
        td = T[T.day == d].sort_values("sig")
        if not len(td):
            continue
        ctx = arena.context(d)
        items = list(zip(td.tag, td.side))
        for v in ("overall", "pertag"):
            for s in SEEDS:
                tr, ok = null_day(ctx, items, RNG[(v, s)], v == "pertag")
                miss += (not ok)
                for t in tr:
                    t["split"] = sp
                NULL[(v, s)] += tr
        # (c) truncation probe on found + judged
        if sp in ("found", "judged"):
            streams = {"gk_mom": L.gk(0.80), "fb_or15": L.fb(), "hmm_follow10": L.hmm(10, 0.2, 0.7)}
            gkmod = sys.modules.get("gk")
            if gkmod is not None:
                gkmod._C.clear()
            full = {k: [(int(x[0]), x[1]) for x in f(ctx) or []] for k, f in streams.items()}
            for r in td.itertuples():
                i = int(r.sig)
                D2 = arena.FL.Day(dict(ctx["D"]))
                for k in ("fwd", "fs"):
                    a = np.array(D2[k], float).copy(); a[i + 1:] = np.nan; D2[k] = a
                M = ctx["M"]
                M2 = M[M.i <= i].reset_index(drop=True) if M is not None else None
                c2 = dict(ctx, D=D2, X=lab1s.feats_full(D2), M=M2)
                if gkmod is not None:
                    gkmod._C.clear()
                tag = r.tag
                f = streams[tag]
                tr_sig = [(int(x[0]), x[1]) for x in f(c2) or []]
                fires = (i, r.side) in tr_sig
                pref_full = sorted(x for x in full[tag] if x[0] <= i)
                pref_tr = sorted(x for x in tr_sig if x[0] <= i)
                TRUNC.append(dict(day=d, sig=i, tag=tag, side=r.side, fires=fires, prefix_equal=pref_full == pref_tr))
            if gkmod is not None:
                gkmod._C.clear()
        print(sp, d, len(td), f"{time.time() - t0:.0f}s", flush=True)

TR = pd.DataFrame(TRUNC); TR.to_csv(os.path.join(OUT, "v2_trunc.csv"), index=False)
print("truncation probe:", len(TR), "signals; fire", int(TR.fires.sum()), "prefix equal", int(TR.prefix_equal.sum()), flush=True)
print("null days not matched exactly:", miss)

rows = []
for sp in ("found", "judged", "window"):
    dd = split_days(sp)
    si = arena.stats(T[T.split == sp], dd)
    rows.append(dict(split=sp, what="idea", **si))
    for v in ("overall", "pertag"):
        ss = []
        for s in SEEDS:
            N_ = pd.DataFrame(NULL[(v, s)])
            st = arena.stats(N_[N_.split == sp] if len(N_) else N_, dd)
            ss.append(st)
            rows.append(dict(split=sp, what=f"null_{v}_s{s}", **st))
        rows.append(dict(split=sp, what=f"null_{v}_MEAN", trades=np.mean([x.get("trades", 0) for x in ss]),
                         per_trade=round(np.mean([x.get("per_trade", 0) for x in ss]), 2),
                         day_sum=round(np.mean([x.get("day_sum", 0) for x in ss]), 1),
                         winners=round(np.mean([x.get("winners", 0) for x in ss]), 1),
                         per_trade_sd=round(np.std([x.get("per_trade", 0) for x in ss], ddof=1), 2),
                         day_sum_sd=round(np.std([x.get("day_sum", 0) for x in ss], ddof=1), 1)))
X = pd.DataFrame(rows)
X.to_csv(os.path.join(OUT, "v2_null.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(X[[c for c in ("split", "what", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "per_trade_sd", "day_sum_sd") if c in X]].to_string(index=False))
for (v, s), lst in NULL.items():
    pd.DataFrame(lst).to_parquet(os.path.join(OUT, f"null_{v}_s{s}.parquet"))

# (b) concentration
tot = 0.0; tot_wo = 0.0
top = FJ.sort_values("ret", ascending=False).head(5)
for sp in ("found", "judged"):
    dd = split_days(sp)
    a = T[T.split == sp]
    tot += arena.stats(a, dd)["day_sum"]
    b = a.drop(index=[k for k in top.index if k in a.index])
    tot_wo += arena.stats(b, dd).get("day_sum", 0.0)
print("top5 trades:", top[["day", "tag", "side", "ret", "why"]].to_dict("records"))
print(f"concentration: total day_sum found+judged {tot:.1f}, without top5 {tot_wo:.1f}, share {100 * (tot - tot_wo) / tot:.1f}%"
      f"; simple ret-sum share {100 * top.ret.sum() / FJ.ret.sum():.1f}%")
json.dump(dict(total=tot, without_top5=tot_wo, share=100 * (tot - tot_wo) / tot, simple=100 * top.ret.sum() / FJ.ret.sum()),
          open(os.path.join(OUT, "v2_conc.json"), "w"))
print("done", f"{time.time() - t0:.0f}s")
