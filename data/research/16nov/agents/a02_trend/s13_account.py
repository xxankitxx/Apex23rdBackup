"""s13: the in-sample leads and near-misses as vetoes on the LIVE ACCOUNT (lab.account + lab.compare), on c20_9y's own
trades (lab.veto_test) and on each sibling. True = block. A missing item never blocks (the trade is taken)."""
from common import *


def norm(w):
    return not w.get("expiry_day")


def lt(w, k, v):
    x = w.get(k)
    return x is not None and x < v


def gt(w, k, v):
    x = w.get(k)
    return x is not None and x > v


V = {
    "N1 normal day and vwap_ext < -26": lambda w: norm(w) and lt(w, "vwap_ext", -26),
    "N1b normal day and vwap_ext < -20": lambda w: norm(w) and lt(w, "vwap_ext", -20),
    "N1c normal day and vwap_ext < -30": lambda w: norm(w) and lt(w, "vwap_ext", -30),
    "N2 normal day and hmm_p < 0.8": lambda w: norm(w) and lt(w, "hmm_p", 0.8),
    "N3 normal day and hmm_state <= 1": lambda w: norm(w) and w.get("hmm_state") is not None and w["hmm_state"] <= 1,
    "N4 regime DIRECTIONAL and not regime_with": lambda w: w.get("regime") == "DIRECTIONAL" and w.get("regime_with") is False,
    "N5 normal day and dir60 == -1": lambda w: norm(w) and w.get("dir60") == -1,
    "N6 normal day and er_day > 0.15": lambda w: norm(w) and gt(w, "er_day", 0.15),
    "N7 normal day and reversals60 > 30": lambda w: norm(w) and gt(w, "reversals60", 30),
    "N8 normal day and give < 0.1": lambda w: norm(w) and lt(w, "give", 0.1),
    "N9 normal day and pos_dir > 0.9": lambda w: norm(w) and gt(w, "pos_dir", 0.9),
    "A1 any day and er_day > 0.15": lambda w: gt(w, "er_day", 0.15),
    "A2 any day and pos_dir > 0.92": lambda w: gt(w, "pos_dir", 0.92),
    "A3 any day and regime == UNCERTAIN": lambda w: w.get("regime") == "UNCERTAIN",
    "X1 expiry day and pos_dir > 0.96": lambda w: (not norm(w)) and gt(w, "pos_dir", 0.96),
    "X2 expiry day and regime == UNCERTAIN": lambda w: (not norm(w)) and w.get("regime") == "UNCERTAIN",
    "X3 expiry day and regime_ext_pct > 94": lambda w: (not norm(w)) and gt(w, "regime_ext_pct", 94),
    "X4 expiry day and give < 0.05": lambda w: (not norm(w)) and lt(w, "give", 0.05),
    "X5 expiry day and er_day > 0.09": lambda w: (not norm(w)) and gt(w, "er_day", 0.09),
    "X6 expiry day and with_share30 < 0.47": lambda w: (not norm(w)) and lt(w, "with_share30", 0.47),
}
base = lab.account()
sb = lab.summary(base)
print(f"baseline live account: sum {sb['sum_pct']:+.1f}, without best day {sb['sum_without_best_day']:+.1f}, days up {sb['days_up']}/13, trades {sb['trades']}, "
      f"winners {sb['winners']}, losers {sb['losers']}")
df = load()
rows = []
for name, fn in V.items():
    def admit(trig, m, t, taken, books, fn=fn):
        return "veto" if fn(t.get("weather_trig") or {}) else None

    res = lab.account(admit=admit)
    s = lab.summary(res)
    c = lab.compare(res, base, show=False)

    def mask(row, fn=fn):
        w = {k[2:]: (None if (v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v))) else v) for k, v in row.items() if k.startswith("w_")}
        for k in ("regime_with", "expiry_day"):
            if w.get(k) is not None:
                w[k] = bool(w[k])
        return fn(w)

    vt = lab.veto_test(mask, books=["c20_9y"], show=False)
    sib = []
    for b in ("c20_9s", "c20_9v", "c20_9x", "c20_9t"):
        x = lab.veto_test(mask, books=[b], show=False, n_perm=2000)
        sib.append(f"{b[4:]}: {x['blocked']} ({x['blocked_winners']}W) {x['blocked_sum_ret']:+.0f} p{x['p_shuffle']:.2f}")
    print(f"\n{name}")
    print(f"   c20_9y own trades: blocks {vt['blocked']} on {vt['days_with_a_block']} days, {vt['blocked_winners']}W/{vt['blocked_losers']}L, sum {vt['blocked_sum_ret']:+.1f}, "
          f"mean {vt['blocked_mean_ret']}, shuffle p {vt['p_shuffle']:.3f}")
    print("   siblings:", " | ".join(sib))
    print(f"   ACCOUNT: sum {s['sum_pct']:+.1f} ({c['sum_diff']:+.1f}), without best day {s['sum_without_best_day']:+.1f}, days up {s['days_up']}, trades {s['trades']}, "
          f"winners {s['winners']}, losers {s['losers']}, blocked {s['blocked']}; better on {c['better']}, worse on {c['worse']}, sign-flip p {c['p_signflip']:.3f}")
    print("   by day:", "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05))
    rows.append(dict(name=name, blk=vt["blocked"], days=vt["days_with_a_block"], W=vt["blocked_winners"], L=vt["blocked_losers"], blk_sum=vt["blocked_sum_ret"],
                     p_shuffle=vt["p_shuffle"], acct_sum=s["sum_pct"], acct_diff=c["sum_diff"], better=c["better"], worse=c["worse"], p_flip=c["p_signflip"],
                     acct_trades=s["trades"], acct_W=s["winners"], acct_L=s["losers"], acct_blocked=s["blocked"]))
T = pd.DataFrame(rows)
T.to_csv(os.path.join(HERE, "out_s13_account.csv"), index=False)
print("\n", T.to_string(index=False))
