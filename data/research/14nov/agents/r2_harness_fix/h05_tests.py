"""r2_harness_fix h05: small reproducible tests, one per defect. Each prints PASS (the defect is demonstrated / the fix
behaves) or FAIL with the numbers. Read-only on the shared data; arena.py is not edited (in-memory swaps restored).

    py -3.13 h05_tests.py
"""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\auditor")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s
import arena_patch as AP

RES = {}


def out(name, ok, **kw):
    RES[name] = dict(ok=bool(ok), **kw)
    print(("PASS " if ok else "FAIL ") + name, json.dumps(kw, default=str))


def t1_iv_lookahead(day="2026-06-10", m=100):
    """(e) a change in minute m's option close (known at 60m+59) moves arena's price 49 s earlier; zoh does not."""
    ctx = arena.context(day); D = ctx["D"]
    s = 60 * m + 10
    K = arena.pick_strike(D, s, "CE", 0.52)
    p0 = arena.realiv_series(D, K, "CE")
    AP._GRID.clear(); AP._IVM.clear(); AP._PM.clear()
    z0 = AP.realiv_series_v2(D, K, "CE", "zoh")
    wx = arena._wx(day); keep = wx
    mod = wx.copy()
    t = pd.to_datetime(mod.datetime); mm = (t.dt.hour * 60 + t.dt.minute - 555).to_numpy()
    sel = (mod.what == f"opt:{int(K)}:call").to_numpy() & (mm == m)
    mod.loc[sel, "close"] = mod.loc[sel, "close"] * 1.10
    arena._WXC[day] = mod
    try:
        p1 = arena.realiv_series(D, K, "CE")
        AP._GRID.clear(); AP._IVM.clear()
        z1 = AP.realiv_series_v2(D, K, "CE", "zoh")
    finally:
        arena._WXC[day] = keep; AP._GRID.clear(); AP._IVM.clear()
    moved = float(p1[s] / p0[s] - 1) * 100
    out("t1_iv_lookahead", abs(moved) > 0.05 and abs(z1[s] / z0[s] - 1) < 1e-9,
        day=day, K=K, second=FL.hm(s) + ":10", bumped="minute %s close +10%%" % FL.hm(60 * m),
        arena_price_move_pct_49s_before=round(moved, 3), zoh_move_pct=round(float(z1[s] / z0[s] - 1) * 100, 6),
        zoh_move_pct_at_close=round(float(z1[60 * m + 59] / z0[60 * m + 59] - 1) * 100, 3))


def t2_pool_displacement():
    """(a) an idea that makes 0 % scores +10 % pooled_gain by blocking a -10 % champion trade."""
    C = pd.DataFrame([dict(day="2026-01-01", i_in=1000, i_out=3000, ret=-10.0, side="CE")])
    I = pd.DataFrame([dict(day="2026-01-01", i_in=900, i_out=1100, ret=0.0, side="PE")])
    both = arena.pool(C, I)
    dd = ["2026-01-01"]
    g = arena.stats(both, dd)["day_sum"] - arena.stats(C, dd)["day_sum"]
    out("t2_pool_displacement", g > 9.9, idea_ret=0.0, champion_ret=-10.0, pooled_gain=g, kept=both[["i_in", "ret"]].to_dict("records"))


def t3_drop_free():
    """(b) a put whose strike is outside the downloaded 13 vanishes, 'free' is not advanced, and a call 60 s later is
    bought while the real account would still hold the put."""
    M = pd.read_csv(os.path.join(HERE, "manifest_days.csv"))
    cand = M[(M.split.isin(["found", "judged"])) & (M.typ == "normal") & ((M.above_kmax > 0) | (M.below_kmin > 0))].day.tolist()
    for day in cand:
        ctx = arena.context(day)
        if ctx is None:
            continue
        D = ctx["D"]; wx = arena._wx(day)
        keys = set(wx.what.unique())
        for i in range(600, 345 * 60 - 120, 30):
            for a, b in (("PE", "CE"), ("CE", "PE")):
                Ka = arena.pick_strike(D, i, a, 0.52); Kb = arena.pick_strike(D, i + 60, b, 0.52)
                if Ka is None or Kb is None:
                    continue
                if f"opt:{int(Ka)}:{'call' if a == 'CE' else 'put'}" not in keys and f"opt:{int(Kb)}:{'call' if b == 'CE' else 'put'}" in keys:
                    sig = [(i, a, "first"), (i + 60, b, "second")]
                    old = arena.run_day(ctx, sig)
                    new = AP.run_day_v2(ctx, sig, fallback="model")
                    out("t3_drop_free", len(old) == 1 and old[0]["tag"] == "second" and new[0]["tag"] == "first",
                        day=day, second=FL.hm(i), first=(a, Ka), second_sig=(b, Kb),
                        arena=[(t["tag"], t["price"], round(t["ret"], 2)) for t in old],
                        fixed=[(t["tag"], t["price"], round(t["ret"], 2)) for t in new])
                    return
    out("t3_drop_free", False, note="no case found")


def t4_meta_coords():
    """(c) ctx meta pc / gap are raw-future values; the forward is spot-like. On the session after a monthly roll the
    raw gap carries the basis change."""
    B = pd.read_csv(os.path.join(HERE, "h04_basis.csv")) if os.path.exists(os.path.join(HERE, "h04_basis.csv")) else None
    lab = lab1s.meta(); ks = sorted(lab)
    days = [d for d in arena.sessions("found") if d in lab]
    err = [(abs(lab[d]["basis"] - lab[ks[ks.index(d) - 1]]["basis"]), d) for d in days]
    e, day = max(err)
    ctx = arena.context(day)
    ms = AP.meta_spot(day)
    out("t4_meta_coords", abs(ctx["meta"]["gap"] - ms["gap"]) > 20 and abs(ctx["meta"]["pc"] - ms["pc"]) > 5,
        day=day, meta_pc_raw=round(ctx["meta"]["pc"], 1), pc_spot=round(ms["pc"], 1), fwd_09_16=round(float(ctx["D"]["fwd"][60]), 1),
        gap_raw=round(ctx["meta"]["gap"], 1), gap_spot=round(ms["gap"], 1), em=round(ctx["meta"]["em"], 1),
        c_gap_raw=round(float(ctx["M"].c_gap.iloc[0]), 3) if ctx["M"] is not None else None, c_gap_spot=round(ms["gap"] / ms["em"], 3))


def t5_basis_strike():
    """(d) the whole-day median basis vs the 09:20 estimate: the strike arena picks at 10:00 on the worst found day."""
    BT = AP.basis_table()
    days = [d for d in arena.sessions("found") if d not in arena.REC and d in BT.index]
    x = (BT.loc[days, "b_meta"] - BT.loc[days, "b_first5"]).abs().sort_values()
    day = x.index[-1]
    ctx = arena.context(day); D = ctx["D"]
    sh = float(BT.b_meta[day] - BT.b_first5[day])
    Db = FL.Day(dict(D)); Db["fwd"] = D["fwd"] + sh
    i = 45 * 60
    out("t5_basis_strike", abs(sh) > 10, day=day, basis_whole_day=round(float(BT.b_meta[day]), 1), basis_0920=round(float(BT.b_first5[day]), 1),
        shift_pts=round(sh, 1), K_CE_arena=arena.pick_strike(D, i, "CE", 0.52), K_CE_causal=arena.pick_strike(Db, i, "CE", 0.52),
        K_PE_arena=arena.pick_strike(D, i, "PE", 0.52), K_PE_causal=arena.pick_strike(Db, i, "PE", 0.52))


def t6_memo():
    """(memo) calculus/scan.py and tod_regimes/multi.py key the memo on (day, K, side, mode): a shifted forward on the
    same day gets the OLD price; scan.py never clears it (about 180 KB per contract)."""
    day = "2026-06-10"; ctx = arena.context(day); D = ctx["D"]
    K = arena.pick_strike(D, 6000, "CE", 0.52)
    memo = {}

    def mp(D_, K_, s_, m_):
        k = (D_["day"], K_, s_, m_)
        if k not in memo:
            memo[k] = arena._price(D_, K_, s_, m_)
        return memo[k]
    a, _ = mp(D, K, "CE", "realiv")
    Db = FL.Day(dict(D)); Db["fwd"] = D["fwd"] + 25.0
    b, _ = mp(Db, K, "CE", "realiv")
    c, _ = arena._price(Db, K, "CE", "realiv")
    out("t6_memo_key", np.allclose(a, b, equal_nan=True) and not np.allclose(a, c, equal_nan=True),
        note="same key, different forward: memo returns the unshifted series", px_at_6000=[round(float(a[6000]), 2), round(float(c[6000]), 2)],
        bytes_per_entry=int(a.nbytes))


def t7_hook():
    """(hook) run_day drops exits['ext']; run_day_v2 applies it."""
    day = "2026-06-10"; ctx = arena.context(day)
    ext = lambda c: ("HOOK30", np.arange(c["L"]) >= 30)
    sig = [(3600, "CE", "h", dict(ext=ext))]
    a = arena.run_day(ctx, sig); b = AP.run_day_v2(ctx, sig)
    out("t7_hook", a and b and a[0]["why"] != "HOOK30" and b[0]["why"] == "HOOK30",
        arena=(a[0]["why"], a[0]["hold_s"]) if a else None, v2=(b[0]["why"], b[0]["hold_s"]) if b else None)


def t8_meta_leak():
    """(leak) a generator that reads today's closing bar through lab1s.meta() passes the round-1 leakcheck and fails
    h03's."""
    import leakcheck, h03_leakcheck2 as L2

    def gen(ctx):
        c = lab1s.meta()[ctx["day"]]["c"]
        return [(5 * 60 + 59, "CE" if c[-1] > c[5] else "PE", "peek")]
    r1 = leakcheck.check(gen, ["2026-06-04", "2026-08-24"])
    n, bad, sens = L2.check(gen)
    out("t8_meta_leak", not r1["leaks"] and bool(bad), round1_leaks=len(r1["leaks"]), round2_leaks=len(bad))


if __name__ == "__main__":
    for f in (t2_pool_displacement, t1_iv_lookahead, t7_hook, t6_memo, t3_drop_free, t4_meta_coords, t5_basis_strike, t8_meta_leak):
        try:
            f()
        except Exception as e:
            out(f.__name__, False, error=f"{type(e).__name__}: {e}")
    json.dump(RES, open(os.path.join(HERE, "h05_tests.json"), "w"), indent=1, default=str)
