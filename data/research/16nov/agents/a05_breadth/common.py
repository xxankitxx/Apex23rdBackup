"""common helpers for agent a05_breadth. Everything here reads lab only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

NUM = ["breadth_dir", "breadth60_dir", "breadth900_dir", "breadth_net", "breadth_chg5", "hw_n_with", "hw_disp300",
       "hw_top3_share", "hw_at_ext30", "hw_vol_surge", "hw_book_imb", "lead1_move60", "lead1_move300", "lead3_agree",
       "wmove10", "wmove30", "wmove60", "wmove60_bank", "wmove60_it", "wmove60_energy", "wmove60_other", "basket_gap",
       "bn60", "bn300", "nifty60", "bn_minus_nifty60", "bn_minus_nifty300", "bn_corr30", "bank_z", "fn60", "fn300",
       "sync_dir", "dom_z", "ep_n_cross", "ep_age_s", "lead_s", "agree_same", "agree_other",
       "fires5_same", "fires5_other", "fires30_same", "fires30_other", "flip_n15", "held_same", "held_other"]
CAT = ["ep_type", "ep_first", "ep_with"]
# breadth_n is a constant (14 heavyweights) on every trade: nothing to test.

# the direction a BUYER would expect to hurt (decided before looking at the returns):
#   "lo" = a low value should be bad (veto when the item is BELOW a line), "hi" = a high value should be bad, None = no prior
PRIOR = {"breadth_dir": "lo", "breadth60_dir": "lo", "breadth900_dir": "lo", "breadth_net": "lo", "breadth_chg5": "lo",
         "hw_n_with": "lo", "hw_disp300": "hi", "hw_top3_share": "hi", "hw_at_ext30": None, "hw_vol_surge": "lo",
         "hw_book_imb": "lo", "lead1_move60": "lo", "lead1_move300": "lo", "lead3_agree": "lo",
         "wmove10": "lo", "wmove30": "lo", "wmove60": "lo", "wmove60_bank": "lo", "wmove60_it": "lo", "wmove60_energy": "lo",
         "wmove60_other": "lo", "basket_gap": None, "bn60": "lo", "bn300": "lo", "nifty60": "lo",
         "bn_minus_nifty60": "lo", "bn_minus_nifty300": "lo", "bn_corr30": "lo", "bank_z": "lo", "fn60": "lo", "fn300": "lo",
         "sync_dir": "lo", "dom_z": "lo", "ep_n_cross": "lo", "ep_age_s": "hi", "lead_s": None,
         "agree_same": "lo", "agree_other": "hi", "fires5_same": "lo", "fires5_other": "hi", "fires30_same": None,
         "fires30_other": "hi", "flip_n15": "hi", "held_same": None, "held_other": "hi"}


def book(name="c20_9y"):
    df = lab.trades()
    return df[df["book"] == name].sort_values(["day", "trigger_t"]).reset_index(drop=True)


def shuffle_p(ret, day, mask, n_perm=5000, seed=7):
    """the same test as lab.veto_test: block the same NUMBER of trades at random inside each day; p = share of shuffles
    whose blocked sum is at most the observed one. Vectorised."""
    ret = np.asarray(ret, float)
    mask = np.asarray(mask, bool)
    day = np.asarray(day)
    obs = ret[mask].sum()
    rng = np.random.default_rng(seed)
    tot = np.zeros(n_perm)
    for d in np.unique(day):
        ix = np.where(day == d)[0]
        k = int(mask[ix].sum())
        if k == 0:
            continue
        if k == len(ix):
            tot += ret[ix].sum()
            continue
        r = ret[ix]
        # random k-subsets: argsort of random keys
        keys = rng.random((n_perm, len(ix)))
        sel = np.argpartition(keys, k - 1, axis=1)[:, :k]
        tot += r[sel].sum(axis=1)
    return float((tot <= obs + 1e-12).mean())


def stats(df, mask):
    """what a veto mask removes from the trades in df."""
    mask = np.asarray(mask, bool)
    blk = df[mask]
    keep = df[~mask]
    n = len(blk)
    if n == 0:
        return {"n": 0}
    return {"n": n, "days": int(blk["day"].nunique()), "los": int((blk["ret_pct"] <= 0).sum()), "win": int((blk["ret_pct"] > 0).sum()),
            "sum": round(float(blk["ret_pct"].sum()), 1), "mean": round(float(blk["ret_pct"].mean()), 2),
            "win_share": round(float((blk["ret_pct"] > 0).mean()), 2),
            "kept_mean": round(float(keep["ret_pct"].mean()), 2) if len(keep) else None,
            "kept_wr": round(float((keep["ret_pct"] > 0).mean()), 3) if len(keep) else None}


def admit_veto(block, books=None):
    """admit function: block(w) -> True refuses the trade (for the books in `books`, default: every pool book).
    A missing item (KeyError / TypeError) does NOT refuse here: a veto can only fire on what it can see."""
    def admit(trig, m, t, taken, bks):
        if books is not None and m["book"] not in books:
            return None
        w = t.get("weather_trig") or {}
        try:
            return "veto" if block(w) else None
        except (KeyError, TypeError):
            return None
    return admit
