"""s04: account effect (lab.account + lab.compare) and the official lab.veto_test for the level vetoes that came out of
s02/s03 as the best leads.  Every condition below reads only the photograph at the trigger and the side (CE/PE)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import lab
import math


def ext_ahead(w, rr):
    return w["dist_hi"] if rr == "CE" else w["dist_lo"]


def need10(w):
    return 0.10 * w["premium"] / abs(w["delta"])


# name -> (block(w, rr) on the photograph dict, block(row) on a lab.trades() row)
def rowify(fn):
    def g(r):
        w = {k[2:]: r[k] for k in ("w_dist_hi", "w_dist_lo", "w_premium", "w_delta", "w_pos_dir", "w_gex_wall_ahead", "w_strike_pin",
                                   "w_sl_room_dn_pct", "w_swing_behind", "w_hi_age_min", "w_lo_age_min", "w_strike50_ahead", "w_dte")}
        try:
            v = fn(w, r["rr"])
        except (KeyError, TypeError, ZeroDivisionError):
            return False
        return bool(v) if v == v else False
    return g


CONDS = {
    "A room to day extreme < 0.5 x the +10% move": lambda w, rr: ext_ahead(w, rr) < 0.5 * need10(w),
    "A' same, cut 0.3": lambda w, rr: ext_ahead(w, rr) < 0.3 * need10(w),
    "A'' same, cut 0.7": lambda w, rr: ext_ahead(w, rr) < 0.7 * need10(w),
    "B pos_dir > 0.95": lambda w, rr: w["pos_dir"] > 0.95,
    "B' pos_dir > 0.93": lambda w, rr: w["pos_dir"] > 0.93,
    "B'' pos_dir > 0.97": lambda w, rr: w["pos_dir"] > 0.97,
    "C room to day extreme < 8 pts": lambda w, rr: ext_ahead(w, rr) < 8,
    "C' room to day extreme < 5 pts": lambda w, rr: ext_ahead(w, rr) < 5,
    "C'' room to day extreme < 12 pts": lambda w, rr: ext_ahead(w, rr) < 12,
    "D gex wall ahead < 1.5 x the +10% move": lambda w, rr: w["gex_wall_ahead"] < 1.5 * need10(w),
    "E strike_pin > 21": lambda w, rr: w["strike_pin"] > 21,
    "F sl_room_dn_pct < 1.42": lambda w, rr: w["sl_room_dn_pct"] < 1.42,
    "G swing_behind < 35.9": lambda w, rr: w["swing_behind"] < 35.9,
    "H extreme ahead younger than 1 min": lambda w, rr: (w["hi_age_min"] if rr == "CE" else w["lo_age_min"]) < 1.0,
    "I strike50_ahead < 11": lambda w, rr: w["strike50_ahead"] < 11,
}

if __name__ == "__main__":
    base = lab.account()
    print("BASELINE (the live account):")
    lab.summary(base, show=True)
    for name, fn in CONDS.items():
        print("\n" + "=" * 110 + "\n" + name)

        def admit(trig, m, t, taken, books, fn=fn):
            w = t.get("weather_trig") or {}
            try:
                blk = fn(w, t["rr"])
            except (KeyError, TypeError, ZeroDivisionError):
                return None                      # a missing item does NOT block (a veto needs its evidence)
            return "level veto" if blk else None
        new = lab.account(admit=admit)
        s = lab.summary(new, show=True)
        lab.compare(new, base)
        for b in (["c20_9y"], ["c20_9s"], ["c20_9v"], ["c20_9x"], ["c20_9t"]):
            lab.veto_test(rowify(fn), books=b)
