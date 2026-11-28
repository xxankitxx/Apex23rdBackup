"""ml_linear: causal per-minute features from the forward alone (works on every session, M or not).

feats(ctx) -> DataFrame, one row per decision second i = 60*m + 59 (m = 5..344), every value read from rows <= i.
Signed features are listed in SIGNED; for the put side they are mirrored (x -> -x, ph <-> pl) so ONE model serves
both sides (direction-equivariant)."""
import numpy as np, pandas as pd

MINS = np.arange(5, 345)
SIGNED = ["m1", "m5", "m15", "m30", "m60", "acc5", "acc15", "pos5", "pos20", "pos60", "dpos", "from_open", "from_pc",
          "gap", "dhi", "dlo", "vs_ph", "vs_pl", "dev20"]
UNSIGNED = ["er5", "er20", "er60", "rng20", "rng60", "drng", "rv5", "rv15", "rv60", "tod", "dte", "iv"]


def _cum(fs, f):
    x = pd.Series(fs).ffill().to_numpy()
    return f.accumulate(np.where(np.isfinite(x), x, (np.inf if f is np.minimum else -np.inf)))


def feats(ctx):
    D, X, meta = ctx["D"], ctx["X"], ctx["meta"]
    fs = pd.Series(D["fs"]).ffill().to_numpy()
    em = float(meta["em"]) if meta.get("em") else np.nan
    I = 60 * MINS + 59
    f = fs[I]
    out = {"i": I, "minute": MINS}
    for L, k in ((60, "m1"), (300, "m5"), (900, "m15"), (1800, "m30"), (3600, "m60")):
        out[k] = X[f"mom{L}"][I] / em
    # acceleration: the last window's move minus the one before (second difference of the price path)
    out["acc5"] = (2 * X["mom300"][I] - X["mom600"][I]) / em
    out["acc15"] = (2 * X["mom900"][I] - X["mom1800"][I]) / em
    for W, k in ((300, "pos5"), (1200, "pos20"), (3600, "pos60")):
        hi, lo = X[f"hi{W}"][I], X[f"lo{W}"][I]
        r = hi - lo
        out[k] = np.where(r > 0, (f - lo) / np.where(r > 0, r, 1) - 0.5, 0.0)
    out["rng20"] = X["rng1200"][I] / em
    out["rng60"] = X["rng3600"][I] / em
    for W, k in ((300, "er5"), (1200, "er20"), (3600, "er60")):
        out[k] = X[f"er{W}"][I]
    dhi = _cum(fs, np.maximum)[I]; dlo = _cum(fs, np.minimum)[I]
    dr = dhi - dlo
    out["dpos"] = np.where(dr > 0, (f - dlo) / np.where(dr > 0, dr, 1) - 0.5, 0.0)
    out["drng"] = dr / em
    out["dhi"] = (f - dhi) / em
    out["dlo"] = (f - dlo) / em
    op = meta["open"]; gap = meta["gap"] if meta.get("gap") is not None else 0.0
    pc_adj = op - gap
    out["from_open"] = (f - op) / em
    out["from_pc"] = (f - pc_adj) / em
    out["gap"] = np.full(len(I), gap / em)
    basis_shift = (pc_adj - meta["pc"]) if meta.get("pc") else 0.0
    out["vs_ph"] = (f - (meta["ph"] + basis_shift)) / em if meta.get("ph") else np.zeros(len(I))
    out["vs_pl"] = (f - (meta["pl"] + basis_shift)) / em if meta.get("pl") else np.zeros(len(I))
    # one-minute returns -> realised volatility relative to the day's one-sigma move (per-minute scale)
    prev = np.concatenate([[fs[I[0] - 60]], fs[I[:-1]]])
    r1 = f - prev
    sq = pd.Series(r1 ** 2)
    for k, w in (("rv5", 5), ("rv15", 15), ("rv60", 60)):
        out[k] = np.sqrt(sq.rolling(w, min_periods=1).mean().to_numpy() * 375.0) / em
    # deviation from the 20-minute mean (a cheap VWAP stand-in)
    mean20 = pd.Series(f).rolling(20, min_periods=1).mean().to_numpy()
    out["dev20"] = (f - mean20) / em
    out["tod"] = MINS / 375.0
    out["dte"] = np.full(len(I), float(D["dte"]))
    out["iv"] = np.full(len(I), float(D["iv"]))
    F = pd.DataFrame(out)
    return F


def mirror(F):
    """the put side's view: signed features negated, prior high and low swapped, day high and low swapped."""
    G = F.copy()
    for c in SIGNED:
        if c in G:
            G[c] = -F[c]
    G["vs_ph"], G["vs_pl"] = -F["vs_pl"], -F["vs_ph"]
    G["dhi"], G["dlo"] = -F["dlo"], -F["dhi"]
    return G


# ── the captured-data row (ctx["M"]) mirrored for the put side ────────────────────────────────────────────────────
M_SIGNED = ["f_mom1", "f_mom5", "f_mom15", "f_mom30", "f_mom60", "f_pos20", "f_pos60", "f_daypos", "f_from_open", "f_vwap_d",
            "hw_mv1", "hw_brd1", "hw_bank_x1", "hw_lead1", "hw_mv5", "hw_brd5", "hw_bank_x5", "hw_lead5", "hw_mv15", "hw_brd15",
            "hw_bank_x15", "hw_lead15", "sis_ban1", "sis_ban5", "sis_ban15", "sis_fin1", "sis_fin5", "sis_fin15", "sis_lead1",
            "sis_lead5", "sis_lead15", "o_skew_s", "o_lpcr", "c_gap"]
M_SWAP = [("o_oi_call5", "o_oi_put5"), ("o_oi_call15", "o_oi_put15"), ("o_wall_call", "o_wall_put"),
          ("o_wall_call_dist", "o_wall_put_dist"), ("c_brk_up", "c_brk_dn")]
M_UNSIGNED = ["f_rng20", "f_rng60", "f_dayrng", "f_rv5", "f_rv15", "f_rv60", "f_er20", "o_iv", "o_skew", "o_iv5", "o_iv15",
              "o_iv_rich", "o_vol_pace", "c_rv20"]
M_ALL = M_SIGNED + [a for p in M_SWAP for a in p] + M_UNSIGNED


def m_prep(F):
    F = F.copy()
    if "o_skew" in F:
        F["o_skew_s"] = F["o_skew"]
    if "o_pcr" in F:
        F["o_lpcr"] = np.log(np.clip(F["o_pcr"].astype(float), 1e-3, None))
    return F


def m_mirror(F):
    G = F.copy()
    for c in M_SIGNED:
        if c in G:
            G[c] = -F[c]
    for a, b in M_SWAP:
        if a in G and b in G:
            G[a], G[b] = F[b], F[a]
    # c_brk_up = f - hi20, c_brk_dn = lo20 - f: under the mirrored price they swap exactly (no sign flip)
    return G
