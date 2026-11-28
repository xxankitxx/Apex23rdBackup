"""s11: account effect (lab.account + lab.compare) of the level vetoes after the history check, with the own-trades
numbers of c20_9y (fast shuffle, same test as lab.veto_test).  Photograph items only, plus the side (CE/PE)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import lab
import numpy as np


def ext_ahead(w, rr):
    return w["dist_hi"] if rr == "CE" else w["dist_lo"]


def need10(w):
    return 0.10 * w["premium"] / abs(w["delta"])


def roomx(w, rr):
    return ext_ahead(w, rr) / need10(w)


def pivx(w):
    p = w.get("piv_next_ahead")
    return 99.0 if p is None else p / need10(w)        # no pivot ahead = open air


def piv(w):
    p = w.get("piv_next_ahead")
    return 9999.0 if p is None else p


CONDS = {
    "V1  room to day extreme < 0.5 x  (all days)": lambda w, rr: roomx(w, rr) < 0.5,
    "V1  ... < 0.6 x": lambda w, rr: roomx(w, rr) < 0.6,
    "V1  ... < 0.7 x": lambda w, rr: roomx(w, rr) < 0.7,
    "V1  ... < 0.75 x": lambda w, rr: roomx(w, rr) < 0.75,
    "V1  ... < 1.0 x": lambda w, rr: roomx(w, rr) < 1.0,
    "V1x room < 0.5 x, expiry day only": lambda w, rr: roomx(w, rr) < 0.5 and w["dte"] == 0,
    "V1n room < 0.5 x, normal days only": lambda w, rr: roomx(w, rr) < 0.5 and w["dte"] > 0,
    "V1n room < 0.75 x, normal days only": lambda w, rr: roomx(w, rr) < 0.75 and w["dte"] > 0,
    "V1n room < 1.0 x, normal days only": lambda w, rr: roomx(w, rr) < 1.0 and w["dte"] > 0,
    "V1c room < 0.5 x on expiry day, < 1.0 x on normal days": lambda w, rr: roomx(w, rr) < (0.5 if w["dte"] == 0 else 1.0),
    "V2  pivot ahead < 30 pts, normal days": lambda w, rr: piv(w) < 30 and w["dte"] > 0,
    "V2  pivot ahead < 40 pts, normal days": lambda w, rr: piv(w) < 40 and w["dte"] > 0,
    "V2  pivot ahead < 50 pts, normal days": lambda w, rr: piv(w) < 50 and w["dte"] > 0,
    "V2  pivot ahead < 0.75 x, normal days": lambda w, rr: pivx(w) < 0.75 and w["dte"] > 0,
    "V2  pivot ahead < 1.0 x, normal days": lambda w, rr: pivx(w) < 1.0 and w["dte"] > 0,
    "V2  pivot ahead < 1.25 x, normal days": lambda w, rr: pivx(w) < 1.25 and w["dte"] > 0,
    "V2a pivot ahead < 40 pts, all days": lambda w, rr: piv(w) < 40,
    "V3  with the opening gap, normal days (gap_pts > 0)": lambda w, rr: w["gap_pts"] > 0 and w["dte"] > 0,
    "V3  with the gap > 50 pts, normal days": lambda w, rr: w["gap_pts"] > 50 and w["dte"] > 0,
    "V4  nearer of pivot / day extreme < 0.75 x, normal days": lambda w, rr: min(pivx(w), roomx(w, rr)) < 0.75 and w["dte"] > 0,
    "V4  nearer of the two < 0.5 x, all days": lambda w, rr: min(pivx(w), roomx(w, rr)) < 0.5,
    "V5  V1 (0.5 x, all days) + V2 (pivot < 40 pts, normal days)": lambda w, rr: roomx(w, rr) < 0.5 or (piv(w) < 40 and w["dte"] > 0),
}
KEYS = ("dist_hi", "dist_lo", "premium", "delta", "piv_next_ahead", "dte", "gap_pts")


def row_mask(df, fn):
    out = []
    for _, r in df.iterrows():
        w = {k: (None if r["w_" + k] != r["w_" + k] else r["w_" + k]) for k in KEYS}
        try:
            out.append(bool(fn(w, r["rr"])))
        except (KeyError, TypeError, ZeroDivisionError):
            out.append(False)
    return np.array(out)


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    base = lab.account()
    print("BASELINE (the live account):")
    lab.summary(base, show=True)
    df = C.table(["c20_9y"])
    R = C.perm_returns(df, 5000, 7)
    for name, fn in CONDS.items():
        if only and not name.startswith(only):
            continue
        print("\n" + "=" * 100 + "\n" + name)

        def admit(trig, m, t, taken, books, fn=fn):
            w = t.get("weather_trig") or {}
            try:
                blk = fn(w, t["rr"])
            except (KeyError, TypeError, ZeroDivisionError):
                return None                      # a missing item does not block
            return "level veto" if blk else None
        new = lab.account(admit=admit)
        lab.summary(new, show=True)
        lab.compare(new, base)
        m = row_mask(df, fn)
        s = C.veto_stats(df, m, R)
        byd = df[m].groupby("day").ret_pct.agg(["size", "sum"]).round(1)
        print(f"c20_9y own trades: blocks {s['n']} of {len(df)} ({s['lose']} L, {s['win']} W) on {s['days']} days, sum {s['sum']:+.1f}, mean {s['mean']:+.2f}, "
              f"winners share {s['win_share']:.2f}, shuffle p {s.get('p', float('nan')):.4f}")
        print("   by day: " + "  ".join(f"{d[5:]} {int(r['size'])}/{r['sum']:+.0f}" for d, r in byd.iterrows()))
