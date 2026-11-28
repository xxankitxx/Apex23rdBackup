"""Shared helpers for agent a03_levels (price structure and levels around the entry).

feat(w, rr, delta, premium) -> dict of LEVEL features in the trade's direction, from the photograph only.
Every feature uses only what was known at the trigger (w_* items, the side CE/PE, the option's delta and premium).
"""
import math
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RAW = """dist_hi dist_lo or_pos or15_pos or30_pos or45_pos or_late range_on to_pdh to_pdl to_pdc pd_range range_vs_pd
inside_pd pivot_dist piv_next_ahead strike50_ahead strike_pin round_dist swing_ahead swing_behind sl_room_up_pct
sl_room_dn_pct sl_n_res sl_n_sup sl_next_res wall_up wall_dn wall_room gex_regime gex_balance gex_flip_ahead
gex_wall_ahead gex_wall_behind max_pain_dist hi_age_min lo_age_min gap_pts gap_filled""".split()


def _f(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return math.nan
    return x if math.isfinite(x) else math.nan


def feat(w, rr):
    """w: photograph dict (keys without the w_ prefix); rr: 'CE' or 'PE'. Returns numeric features, NaN if missing."""
    d = 1.0 if rr == "CE" else -1.0
    g = lambda k: _f(w.get(k))  # noqa: E731
    o = {}
    # raw, already direction-free or already signed in the photograph
    for k in ("pd_range", "range_vs_pd", "pivot_dist", "piv_next_ahead", "strike50_ahead", "strike_pin", "round_dist",
              "swing_ahead", "swing_behind", "sl_room_up_pct", "sl_room_dn_pct", "sl_n_res", "sl_n_sup", "wall_room",
              "gex_balance", "gex_flip_ahead", "gex_wall_ahead", "gex_wall_behind", "max_pain_dist", "gap_pts"):
        o[k] = g(k)
    # the day's extremes, in the trade's direction
    hi, lo = g("dist_hi"), g("dist_lo")
    o["ext_ahead"] = hi if d > 0 else lo            # points to the day's extreme the trade must reach / break
    o["ext_behind"] = lo if d > 0 else hi
    rng = hi + lo
    o["day_range"] = rng
    o["pos_dir"] = (o["ext_behind"] / rng) if rng and rng > 0 else math.nan   # 1 = at the extreme ahead
    # opening ranges, in the trade's direction (1 = at the OR edge ahead, >1 = beyond it)
    for k in ("or_pos", "or15_pos", "or30_pos", "or45_pos"):
        v = g(k)
        o[k + "_dir"] = v if d > 0 else 1.0 - v
    # yesterday's levels: distance AHEAD (positive = the level is still in front of the trade)
    o["pdx_ahead"] = g("to_pdh") if d > 0 else -g("to_pdl")      # yesterday's extreme on the trade's side
    o["pdx_behind"] = -g("to_pdl") if d > 0 else g("to_pdh")     # the other extreme (positive = behind us, inside)
    o["pdc_ahead"] = g("to_pdc") * d
    c = [x for x in (g("to_pdh") * d, g("to_pdl") * d, g("to_pdc") * d) if x == x and x > 0]
    o["pd_next_ahead"] = min(c) if c else math.nan
    o["inside_pd"] = _f(w.get("inside_pd"))
    o["range_on"] = _f(w.get("range_on"))
    o["gap_filled"] = _f(w.get("gap_filled"))
    o["gap_abs"] = abs(g("gap_pts"))
    # the age of the extreme ahead / behind
    o["ext_age_ahead"] = g("hi_age_min") if d > 0 else g("lo_age_min")
    o["ext_age_behind"] = g("lo_age_min") if d > 0 else g("hi_age_min")
    # OI wall behind
    o["wall_behind"] = g("wall_dn") if d > 0 else g("wall_up")
    # gamma regime
    gr = w.get("gex_regime")
    o["gex_dampen"] = (1.0 if gr == "DAMPEN" else 0.0) if isinstance(gr, str) else math.nan
    o["gex_amplify"] = (1.0 if gr == "AMPLIFY" else 0.0) if isinstance(gr, str) else math.nan
    # the nearest of all the levels ahead (points)
    cand = [o["ext_ahead"], o["pd_next_ahead"], o["piv_next_ahead"], o["swing_ahead"], o["wall_room"], o["gex_wall_ahead"],
            o["round_dist"]]
    cand = [x for x in cand if x == x and x > 0]
    o["near_any_ahead"] = min(cand) if cand else math.nan
    # the move the option needs for +10 %: 0.10 * premium / |delta| underlying points (first order)
    prem, dl = g("premium"), abs(g("delta"))
    need = 0.10 * prem / dl if prem == prem and dl == dl and dl > 0.05 else math.nan
    o["need10_pts"] = need
    for k in ("ext_ahead", "swing_ahead", "pd_next_ahead", "piv_next_ahead", "wall_room", "gex_wall_ahead", "round_dist",
              "strike50_ahead", "near_any_ahead", "pdx_ahead"):
        o[k + "_x10"] = o[k] / need if need == need and need > 0 else math.nan      # room in units of the +10 % move
    return o


def table(books=("c20_9y",)):
    """lab.trades() rows of `books` with the level features as f_* columns."""
    df = lab.trades()
    df = df[df["book"].isin(list(books))].copy().reset_index(drop=True)
    rows = []
    for _, r in df.iterrows():
        w = {k: r.get("w_" + k) for k in RAW + ["premium", "delta"]}
        rows.append(feat(w, r["rr"]))
    F = pd.DataFrame(rows).add_prefix("f_")
    return pd.concat([df, F], axis=1)


def perm_returns(df, n_perm=5000, seed=7):
    """N x P matrix: the trades' ret_pct shuffled WITHIN each day (the lab's shuffle test, vectorised)."""
    rng = np.random.default_rng(seed)
    r = df["ret_pct"].to_numpy(float)
    R = np.empty((len(df), n_perm))
    for _, idx in df.groupby("day").indices.items():
        idx = np.asarray(idx)
        for p in range(n_perm):
            R[idx, p] = r[rng.permutation(idx)]
    return R


def veto_stats(df, mask, R=None):
    """the numbers the bar asks for, for a boolean block-mask on df (one book's own trades)."""
    mask = np.asarray(mask, bool)
    r = df["ret_pct"].to_numpy(float)
    blk = r[mask]
    out = {"n": int(mask.sum()), "days": int(df.loc[mask, "day"].nunique()), "sum": float(blk.sum()) if len(blk) else 0.0,
           "mean": float(blk.mean()) if len(blk) else math.nan, "win": int((blk > 0).sum()), "lose": int((blk <= 0).sum())}
    out["win_share"] = out["win"] / out["n"] if out["n"] else math.nan
    if R is not None and out["n"]:
        S = mask.astype(float) @ R
        out["p"] = float((S <= out["sum"] + 1e-12).mean())
        sd = S.std()
        out["z"] = float((out["sum"] - S.mean()) / sd) if sd > 0 else 0.0
    return out
