"""the condition sets of this aspect, as data, so the same condition can be applied to a DataFrame of trades (own-trade
statistics) and inside lab.account (the account effect).
A simple condition is (item, op, line) with op in "<", ">", "<=", "==". A condition is a tuple of 1 or 2 of them (AND)."""
import itertools
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import NUM, CAT, lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

QS = (0.2, 0.33, 0.5, 0.67, 0.8)

NATURAL = [("breadth_dir", "<", 0.5), ("breadth_net", "<", 0.0), ("hw_n_with", "<=", 6), ("lead3_agree", "<=", 1), ("bn300", "<", 0.0),
           ("fn300", "<", 0.0), ("ep_with", "==", False), ("lead1_move300", "<", 0.0), ("breadth900_dir", "<", 0.5), ("wmove60", "<", 0.0),
           ("bn_minus_nifty300", "<", 0.0), ("breadth_chg5", "<", 0.0), ("dom_z", "<", 0.0), ("bank_z", "<", 0.0),
           ("hw_book_imb", "<", 0.0), ("hw_at_ext30", "<", 0.05)]
# the second round of natural lines: the last 10-60 seconds (is the bounce there yet?) and the other books
NATURAL2 = [("wmove10", "<", 0.0), ("wmove30", "<", 0.0), ("nifty60", "<", 0.0), ("bn60", "<", 0.0), ("fn60", "<", 0.0),
            ("breadth60_dir", "<", 0.5), ("lead1_move60", "<", 0.0), ("bn_minus_nifty60", "<", 0.0),
            ("wmove60_bank", "<", 0.0), ("wmove60_it", "<", 0.0), ("wmove60_energy", "<", 0.0), ("wmove60_other", "<", 0.0),
            ("held_other", ">", 0), ("held_same", "==", 0), ("fires5_same", "==", 0), ("lead_s", "<", 0.0), ("basket_gap", "<", 0.0),
            ("ep_type", "==", "BASKET-LED"), ("ep_type", "==", "CO-FIRST")]


def name(cond):
    return " and ".join(f"{it} {op} {line!r}" if isinstance(line, (str, bool)) else f"{it} {op} {line:.4g}" for it, op, line in cond)


def py(cond):
    """the condition as Python on w (True = block)."""
    return " and ".join(f'w["{it}"] {op} {line!r}' if isinstance(line, (str, bool)) else f'w["{it}"] {op} {line:.4g}' for it, op, line in cond)


def _one(v, op, line):
    if op == "<":
        return v < line
    if op == ">":
        return v > line
    if op == "<=":
        return v <= line
    return v == line


def mask(df, cond):
    """boolean array over the rows of df: True = the condition holds (a missing item = False: no veto on what is not seen)."""
    m = np.ones(len(df), bool)
    for it, op, line in cond:
        col = df["w_" + it]
        if isinstance(line, (str, bool)):
            x = (col == line)
            m &= x.fillna(False).to_numpy(bool)
        else:
            v = pd.to_numeric(col, errors="coerce").to_numpy(float)
            with np.errstate(invalid="ignore"):
                m &= np.isfinite(v) & _one(v, op, line)
    return m


def quantile_conds(ref):
    """the single-item scan of s03: for each numeric item 5 lines at the 20/33/50/67/80 % points of `ref` (a DataFrame of
    trades), both sides; one condition a value for the categorical items. Duplicated masks on ref are dropped."""
    out = []
    for it in NUM:
        v = pd.to_numeric(ref["w_" + it], errors="coerce").to_numpy(float)
        ok = np.isfinite(v)
        if ok.sum() < 10 or np.unique(v[ok]).size < 2:
            continue
        seen = set()
        for q in QS:
            line = float(np.quantile(v[ok], q))
            for op in ("<", ">"):
                m = ok & _one(v, op, line)
                key = (op, tuple(np.where(m)[0]))
                if m.sum() < 5 or m.sum() > len(ref) - 5 or key in seen:
                    continue
                seen.add(key)
                out.append(((it, op, line),))
    for it in CAT:
        v = ref["w_" + it]
        for val in v.dropna().unique():
            val = val.item() if hasattr(val, "item") else val
            m = (v == val).fillna(False).to_numpy(bool)
            if m.sum() < 5 or m.sum() > len(ref) - 5:
                continue
            out.append(((it, "==", val),))
    return out


def natural_conds(base=NATURAL):
    return [(a,) for a in base] + [(a, b) for a, b in itertools.combinations(base, 2)]


def pool_trades():
    """every trade of the five pool books, with a key the account simulator can look up: (book, trigger second * 100)."""
    df = lab.trades()
    p = df[df["book"].isin(lab.LIVE_POOL)].copy().reset_index(drop=True)
    tt = p["trigger_t"].where(p["trigger_t"].notna(), p["t_in"])
    p["akey"] = list(zip(p["book"], (tt * 100).round().astype("int64")))
    return p


def admit_from_keys(blocked):
    def admit(trig, m, t, taken, books):
        return "veto" if (m["book"], int(round(float(trig) * 100))) in blocked else None
    return admit


def account_with(pool, m, days=None):
    """the live account with the pool trades flagged in m (bool array over pool rows) refused."""
    blocked = set(pool.loc[m, "akey"])
    return lab.account(admit=admit_from_keys(blocked), days=days)
