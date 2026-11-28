"""s20: the two candidates exactly as handed over, using nothing but lab (re-runnable from this file alone).

P1  block if  w["delta"] < 0 and w["vix_chg5"] <= -0.02      all five pool books
P2  block if  w["dte"] == 0 and w["vix_chg15"] < -0.05       all five pool books
A missing item does NOT block (the trade is taken as today)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402


def _ok(v):
    return v is not None and v == v


def p1_block(w):
    return _ok(w.get("delta")) and _ok(w.get("vix_chg5")) and w["delta"] < 0 and w["vix_chg5"] <= -0.02


def p2_block(w):
    return _ok(w.get("dte")) and _ok(w.get("vix_chg15")) and w["dte"] == 0 and w["vix_chg15"] < -0.05


def admit_from(block):
    def admit(trig, m, t, taken, books):
        return "volatility veto" if block(t.get("weather_trig") or {}) else None
    return admit


def row_mask(block, items):
    def f(row):
        return bool(block({k: row["w_" + k] for k in items}))
    return f


if __name__ == "__main__":
    base = lab.account()
    print("BASELINE"); lab.summary(base, show=True)
    for nm, blk, items in (("P1", p1_block, ("delta", "vix_chg5")), ("P2", p2_block, ("dte", "vix_chg15"))):
        print(f"\n===== {nm}")
        new = lab.account(admit=admit_from(blk))
        lab.summary(new, show=True)
        lab.compare(new, base)
        # the same through lab.photo_admit (a missing item REFUSES there): identical if the items are never missing
        alt = lab.account(admit=lab.photo_admit(lambda w, t, m, blk=blk: not blk(w) and all(_ok(w.get(k)) or True for k in items)))
        print("   through lab.photo_admit:", lab.summary(alt)["sum_pct"])
        for bk in lab.LIVE_POOL:
            lab.veto_test(row_mask(blk, items), books=[bk])
    # missing-item check on the pool's own trades
    df = lab.trades()
    pool = df[df.book.isin(lab.LIVE_POOL)]
    print("\nmissing on the pool's trades:", {k: int(pool["w_" + k].isna().sum()) for k in ("delta", "vix_chg5", "vix_chg15", "dte")}, "of", len(pool))
