"""skeptic checks for ml_gbm pxsym_short_q95: signal delay (+30 s, +120 s) and a random-entry null with the SAME trades
per day and the same side sequence per day, random entry seconds inside the idea's active hours, the idea's own exits
(the 20-minute ladder). Uses arena.context / arena.run_day / arena.stats exactly as arena.trades / arena.evaluate do
(normal days; the idea makes no expiry trades). Pricing memoised per day (deterministic, results unchanged).
Null variants: "span" = uniform over the minute-end decision grid of the idea's active span; "tod" = drawn from the
idea's own decision-minute distribution (found + judged pooled). 5 seeds each."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena
import lab1s


def _ro_minute_feats(day):
    p = os.path.join(arena.FE, f"{day}.parquet")
    if not os.path.exists(p):
        return None
    M = pd.read_parquet(p)
    return M[[c for c in M.columns if not c.startswith("y_")]].reset_index(drop=True)


arena._minute_feats = _ro_minute_feats
_P0 = arena._price
_PC = {"day": None, "c": {}}


def _price_memo(D, K, side, mode):
    if _PC["day"] != D["day"]:
        _PC["day"], _PC["c"] = D["day"], {}
    k = (float(K), side, mode)
    if k not in _PC["c"]:
        _PC["c"][k] = _P0(D, K, side, mode)
    return _PC["c"][k]


arena._price = _price_memo
_HW0 = arena.has_wx
_HW = {}


def _has_wx_frozen(day):
    """one answer per day for the whole run (a downloader is adding real-minute files while this runs)."""
    if day not in _HW:
        _HW[day] = _HW0(day)
    return _HW[day]


arena.has_wx = _has_wx_frozen
G = r"D:\ApexOptions\data\research\14nov\agents\ml_gbm"
SHORT = dict(sl=0.10, trail=25.0, hold=1200, floor="ramp")
SEEDS = [11, 23, 37, 41, 53]
GEN_WF = arena.load_gen(os.path.join(G, "gen_pxsym_short_q95_wf.py"))
GEN_FZ = arena.load_gen(os.path.join(G, "gen_pxsym_short_q95.py"))

IDEA = {"found": pd.read_parquet(os.path.join(HERE, "rerun_wf_found.parquet"))}
_jw = pd.read_parquet(os.path.join(HERE, "rerun_frozen_jw.parquet"))
IDEA["judged"] = _jw[_jw.split == "judged"].reset_index(drop=True)
IDEA["window"] = _jw[_jw.split == "window"].reset_index(drop=True)
POOLDEC = pd.concat([IDEA["found"], IDEA["judged"]]).i_in.to_numpy() - 1
LO, HI = int(POOLDEC.min()), int(POOLDEC.max())
GRID = np.arange(LO, HI + 1, 60)                       # the idea's own decision grid (60 m + 59) inside its span
assert (GRID % 60 == 59).all()
_cnt = pd.Series(POOLDEC).value_counts()
W_TOD = np.array([_cnt.get(g, 0) for g in GRID], float) + 0.0
W_TOD = W_TOD / W_TOD.sum()


def shifted(gen, d):
    def f(ctx):
        return [(int(s[0]) + d,) + tuple(s[1:]) for s in (gen(ctx) or [])]
    return f


G_SLOT = 1320          # worst-case decision-to-next-decision slot: hold 1200 s + 1 s fill + 1 s exit + 60 s cool -> next grid point


def null_sigs(ctx, sides, seed, w):
    """exact count: trade k is drawn (uniform, or by the idea's time-of-day weights) on the grid in [free, cap], where
    cap leaves worst-case room for the trades still to place; when even that does not fit, the earliest grid point."""
    n = len(sides)
    if n == 0:
        return [], 0
    rng = np.random.default_rng([seed, int(ctx["day"].replace("-", "")), 7])
    out, free, k, fails = [], arena.NORM["t0"], 0, 0
    while k < n and fails < 300:
        r = n - k
        cap = HI - (r - 1) * G_SLOT
        ok = (GRID >= free) & (GRID <= cap)
        if not ok.any():
            ok2 = GRID >= free
            if not ok2.any():
                break
            t = int(GRID[ok2][0])
        else:
            p = None
            if w is not None and w[ok].sum() > 0:
                p = w[ok] / w[ok].sum()
            t = int(rng.choice(GRID[ok], p=p))
        tr = arena.run_day(ctx, [(t, sides[k], "null", SHORT)])
        if not tr:
            fails += 1
            free = t + 1          # no fill there: move on
            continue
        out.append((t, sides[k], "null", SHORT))
        free = tr[0]["i_out"] + 60
        k += 1
    return out, n - k


def null_sigs_v2(ctx, sides, seed, w):
    n = len(sides)
    if n == 0:
        return [], 0
    rng = np.random.default_rng([seed, int(ctx["day"].replace("-", ""))])

    def draw(free, m):
        ok = GRID >= free
        if not ok.any():
            return []
        p = None if w is None else (w[ok] / w[ok].sum() if w[ok].sum() > 0 else None)
        return [int(x) for x in rng.choice(GRID[ok], size=m, replace=True, p=p)]

    pend = sorted(draw(0, n))
    out, free, k, fails = [], arena.NORM["t0"], 0, 0
    while k < n and fails < 300:
        bad = [x for x in pend if x < free]
        pend = [x for x in pend if x >= free]
        if bad:
            pend = sorted(pend + draw(free, len(bad)))
        if not pend:
            break
        t = pend.pop(0)
        tr = arena.run_day(ctx, [(t, sides[k], "null", SHORT)])
        if not tr:
            fails += 1
            pend = sorted(pend + draw(free, 1))
            continue
        out.append((t, sides[k], "null", SHORT))
        free = tr[0]["i_out"] + 60
        k += 1
    return out, n - k


def normal_days(sp):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


if __name__ == "__main__":
    t0 = time.time()
    rows, allT, short = [], [], {}
    for sp in ("found", "judged", "window"):
        dd = normal_days(sp)
        base = GEN_WF if sp == "found" else GEN_FZ
        I = IDEA[sp]
        bys = {d: g.sort_values("i_in").side.tolist() for d, g in I.groupby("day")}
        variants = {"idea": base, "delay30": shifted(base, 30), "delay120": shifted(base, 120)}
        T = {k: [] for k in variants}
        if sp != "window":
            for s in SEEDS:
                T[f"null_span_{s}"] = []; T[f"null_tod_{s}"] = []
        miss = {}
        for n, d in enumerate(dd):
            ctx = arena.context(d)
            if ctx is None:
                continue
            today = {}
            for k, g in variants.items():
                today[k] = arena.run_day(ctx, g(ctx) or [])
                T[k] += today[k]
            if sp != "window":
                sides = [t["side"] for t in sorted(today["idea"], key=lambda t: t["i_in"])]   # this run's idea, same snapshot
                for s in SEEDS:
                    for nm, w in (("span", None), ("tod", W_TOD)):
                        sig, m = null_sigs(ctx, sides, s, w)
                        tr = arena.run_day(ctx, sig)
                        assert len(tr) == len(sig), (d, s, nm)
                        T[f"null_{nm}_{s}"] += tr
                        if m:
                            miss[(nm, s, d)] = m
            if n % 15 == 0:
                print(sp, n, len(dd), d, f"{time.time() - t0:.0f}s", flush=True)
        for k, L in T.items():
            df = pd.DataFrame(L)
            if len(df):
                df["day"] = df["day"]; df["variant"] = k; df["split"] = sp
                allT.append(df)
            st = arena.stats(df if len(df) else None, dd)
            rows.append(dict(split=sp, variant=k, **st))
        short[sp] = {f"{a}|{b}|{c}": v for (a, b, c), v in miss.items()}
        print(pd.DataFrame([r for r in rows if r["split"] == sp]).to_string(index=False), flush=True)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, "v3_null.csv"), index=False)
    pd.concat(allT, ignore_index=True).to_parquet(os.path.join(HERE, "v3_null_trades.parquet"))
    json.dump(dict(lo=LO, hi=HI, shortfall=short), open(os.path.join(HERE, "v3_null_meta.json"), "w"), indent=1)
    print(f"done {time.time() - t0:.0f}s")
