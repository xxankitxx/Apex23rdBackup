"""conds.py: the 48 pre-declared single conditions of s05 (True -> the quick sibling owns the trade), for re-use."""

C = {
    # day type
    "expiry day": lambda w, t, k: w["expiry_day"] is True or w["expiry_day"] == 1,
    "normal day": lambda w, t, k: not w["expiry_day"],
    "dte >= 3": lambda w, t, k: w["dte"] >= 3,
    "dte in 1..2": lambda w, t, k: 1 <= w["dte"] <= 2,
    "dte >= 2": lambda w, t, k: w["dte"] >= 2,
    # trend of the day so far
    "er_day < 0.05": lambda w, t, k: w["er_day"] < 0.05,
    "er_day < 0.08": lambda w, t, k: w["er_day"] < 0.08,
    "er_day < 0.12": lambda w, t, k: w["er_day"] < 0.12,
    "er_day >= 0.08": lambda w, t, k: w["er_day"] >= 0.08,
    "er_day >= 0.12": lambda w, t, k: w["er_day"] >= 0.12,
    # regime
    "regime RANGE or COMPRESSION": lambda w, t, k: w["regime"] in ("RANGE", "COMPRESSION"),
    "regime not DIRECTIONAL": lambda w, t, k: w["regime"] != "DIRECTIONAL",
    "regime DIRECTIONAL": lambda w, t, k: w["regime"] == "DIRECTIONAL",
    "regime_with False": lambda w, t, k: not w["regime_with"],
    "regime_with True": lambda w, t, k: bool(w["regime_with"]),
    "hmm_state 0": lambda w, t, k: w["hmm_state"] == 0,
    "hmm_state 1": lambda w, t, k: w["hmm_state"] == 1,
    "hmm_state >= 2": lambda w, t, k: w["hmm_state"] >= 2,
    # clock
    "mins_open < 60": lambda w, t, k: w["mins_open"] < 60,
    "mins_open < 120": lambda w, t, k: w["mins_open"] < 120,
    "mins_open >= 120": lambda w, t, k: w["mins_open"] >= 120,
    "mins_open >= 180": lambda w, t, k: w["mins_open"] >= 180,
    "mins_open >= 240": lambda w, t, k: w["mins_open"] >= 240,
    "mins_open 120..255 (lunch)": lambda w, t, k: 120 <= w["mins_open"] < 255,
    # volatility
    "strad_state DECAYING": lambda w, t, k: w["strad_state"] == "DECAYING",
    "strad_state DECAYING or FLAT": lambda w, t, k: w["strad_state"] in ("DECAYING", "FLAT"),
    "strad_state WARMING or SPIKE": lambda w, t, k: w["strad_state"] not in ("DECAYING", "FLAT"),
    "vix < 16.6": lambda w, t, k: w["vix"] < 16.6,
    "vix >= 16.6": lambda w, t, k: w["vix"] >= 16.6,
    "range_vs_strad < 1": lambda w, t, k: w["range_vs_strad"] < 1.0,
    "range_vs_strad >= 1": lambda w, t, k: w["range_vs_strad"] >= 1.0,
    "rv_ratio < 1": lambda w, t, k: w["rv_ratio"] < 1.0,
    "rv_ratio >= 1": lambda w, t, k: w["rv_ratio"] >= 1.0,
    "strad_vs_open_pct < -8": lambda w, t, k: w["strad_vs_open_pct"] < -8,
    # greeks of the contract
    "theta_be15 >= 9": lambda w, t, k: w["theta_be15"] >= 9.0,
    "theta_be15 < 9": lambda w, t, k: w["theta_be15"] < 9.0,
    "gamma_theta < 0.006": lambda w, t, k: w["gamma_theta"] < 0.006,
    "gamma_theta >= 0.006": lambda w, t, k: w["gamma_theta"] >= 0.006,
    "iv_vs_med > 0": lambda w, t, k: w["iv_vs_med"] > 0,
    "iv_vs_med <= 0": lambda w, t, k: w["iv_vs_med"] <= 0,
    # the account's own day so far
    "account has a loss today": lambda w, t, k: any(x["pnl_rs"] < 0 for x in k),
    "account's last trade lost": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0,
    "account's last trade won": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] > 0,
    "account is down on the day": lambda w, t, k: sum(x["pnl_rs"] for x in k) < 0,
    "account is up on the day": lambda w, t, k: sum(x["pnl_rs"] for x in k) > 0,
    "account has 2+ trades today": lambda w, t, k: len(k) >= 2,
    "account has no winner > 20 % yet today": lambda w, t, k: bool(k) and max((x["ret_pct"] or 0) for x in k) < 20,
    "first trade of the day": lambda w, t, k: not k,
}
