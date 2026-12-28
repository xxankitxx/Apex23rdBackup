"""The win chance of a held trade, counted and checked (12 Dec 2026, docs/130).

Owner, 12 Dec: "I want you to improve the way probability calculation is done ... Check it against all the trades that
were taken on every taped day. There is no proof from your end that proves that these probability calculations are
accurate."

research/prob12dec set every number the card states against what the option then did, second by second, on every
trade the account's four books took on the 36 counted days (406 entries):
  * the score and the HIGHER/LOWER ODDS badge do not tell winners from losers;
  * nothing known AT ENTRY tells a winner from a loser better than one flat number (tested walk-forward);
  * the reach card's chances are roughly right for +20 %, 7-9 in 100 too low for +10 %, and 11 in 100 too high
    for "the stop comes first";
  * the one number that IS informative is a chance that moves while the trade is held: from the book, the minutes
    held and the gain on the bid now. On days it had never seen it beat the flat number (Brier 0.182 against 0.222)
    and what it said is what happened, within about 5 in 100.

So this module holds two things, both refitted each evening from the stored rows and both carrying their own proof:
    chance(tbl, src, gain_pct, held_s)   the held trade's chance of ending in profit, now
    checked_chips(tbl, reach)            the reach card's entry chances with the counted correction applied
`fit` runs offline (the nightly; scikit-learn). The engine only reads the small table: a dict lookup and one exp().
Nothing here is read for a decision.

    py -3.13 research/conductor/win_chance.py      -> data/learning/win_chance.json (+ win_chance_rows.json)"""
import json
import math
import os
import time

from .. import config

PATH = os.path.join(config.LEARN_DIR, "win_chance.json")
ROWS = os.path.join(config.LEARN_DIR, "win_chance_rows.json")
FAMS = ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk")
ALIAS = {"c20_9y": "ts_c20_9y", "ec_noise_brk": "noise_brk"}
STEP_S = 30                  # the stored path: gain on the bid every 30 s from entry
MAX_S = 3600                 # ... for at most an hour
G_LO, G_HI = -20.0, 40.0     # gain is clipped to this before it is used
M_LO, M_HI = 0.5, 30.0       # minutes held, clipped
C_FIT = 0.01                 # strength of the fit; chosen walk-forward (research/prob12dec/calib.py)
WARM_DAYS = 8                # walk-forward proof: the first days only teach
MIN_TRADES = 60
RECHECK_S = 60.0
ENTRY_S = 60.0               # 13 Dec: younger than this the honest number is the book's own record, not the in-trade count
CHIP_KEYS = ("p10", "p20", "p30", "p_stop")
_cache = {"path": None, "mtime": None, "tbl": None}


def family(src):
    s = ALIAS.get(src, src)
    return s if s in FAMS else None


def _x(fam, gain_pct, minutes):
    g = min(max(float(gain_pct), G_LO), G_HI)
    lm = math.log(min(max(float(minutes), M_LO), M_HI))
    return [1.0 if fam == f else 0.0 for f in FAMS] + [g, lm, g * lm]


def _p(model, x):
    z = model["b"] + sum(w * (v - m) / s for w, v, m, s in zip(model["w"], x, model["mu"], model["sd"]))
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def _readings(trades):
    out = []
    for t in trades:
        for i, g in enumerate(t.get("g30") or ()):
            out.append((t, (i + 1) * STEP_S / 60.0, g))
    return out


def _fit_model(trades):
    """logistic fit of 'ended in profit' on (book, gain now, minutes held); None when there is too little"""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    rd = _readings(trades)
    y = np.array([1 if t["won"] else 0 for t, _, _ in rd], int)
    if len(trades) < MIN_TRADES or len(rd) < 200 or y.min() == y.max():
        return None
    X = np.array([_x(t["fam"], g, m) for t, m, g in rd], float)
    mu = X.mean(0)
    sd = X.std(0) + 1e-9
    m = LogisticRegression(C=C_FIT, max_iter=2000).fit((X - mu) / sd, y)
    return {"mu": [float(v) for v in mu], "sd": [float(v) for v in sd], "w": [float(v) for v in m.coef_[0]],
            "b": float(m.intercept_[0])}


def _logit(p100):
    p = min(max(float(p100), 1.0), 99.0) / 100.0
    return math.log(p / (1.0 - p))


def _shift(trades, pk, hk):
    """the counted correction for one entry chip: the gap, in log-odds, between what the card said and what happened"""
    v = [t for t in trades if t.get(pk) is not None and t.get(hk) is not None]
    if len(v) < MIN_TRADES:
        return None
    said = sum(t[pk] for t in v) / len(v)
    hap = 100.0 * sum(1 for t in v if t[hk]) / len(v)
    return {"d": _logit(hap) - _logit(said), "n": len(v), "said": round(said, 1), "happened": round(hap, 1)}


HAPPENED = {"p10": "t10", "p20": "t20", "p30": "t30", "p_stop": "cstop"}


def _brier(pairs):
    return sum((p - y) ** 2 for p, y in pairs) / len(pairs) if pairs else None


def _proof(trades):
    """walk-forward: each day's trades are scored by a table fitted on earlier days only"""
    days = sorted({t["day"] for t in trades})
    held, flat, chips = [], [], {k: {"card": [], "fixed": []} for k in CHIP_KEYS}
    for i, d in enumerate(days):
        if i < WARM_DAYS:
            continue
        tr = [t for t in trades if t["day"] < d]
        te = [t for t in trades if t["day"] == d]
        model = _fit_model(tr)
        if model is None:
            continue
        rd = _readings(tr)
        base = sum(1 for t, _, _ in rd if t["won"]) / len(rd)
        for t, m, g in _readings(te):
            y = 1.0 if t["won"] else 0.0
            held.append((_p(model, _x(t["fam"], g, m)), y, t["kind"], t["fam"], (t["day"], t["fam"], t["t_in"])))
            flat.append((base, y))
        for k in CHIP_KEYS:
            sh = _shift(tr, k, HAPPENED[k])
            for t in te:
                if t.get(k) is None or t.get(HAPPENED[k]) is None:
                    continue
                y = 1.0 if t[HAPPENED[k]] else 0.0
                chips[k]["card"].append((t[k] / 100.0, y))
                if sh:
                    chips[k]["fixed"].append((1.0 / (1.0 + math.exp(-(_logit(t[k]) + sh["d"]))), y))
    out = {"days": len(days), "warm_days": WARM_DAYS, "readings": len(held)}
    if held:
        pr = [(p, y) for p, y, _, _, _ in held]
        out.update(brier=round(_brier(pr), 4), brier_flat=round(_brier(flat), 4),
                   said=round(100 * sum(p for p, _ in pr) / len(pr), 1), happened=round(100 * sum(y for _, y in pr) / len(pr), 1))
        tab = []
        for lo in range(0, 100, 10):
            v = [(p, y) for p, y in pr if lo <= 100 * p < lo + 10 or (lo == 90 and p >= 1.0)]
            if v:
                tab.append({"lo": lo, "hi": lo + 10, "n": len(v), "said": round(100 * sum(p for p, _ in v) / len(v), 1),
                            "happened": round(100 * sum(y for _, y in v) / len(v), 1)})
        out["table"] = tab
        out["by_kind"] = {}
        for kd in ("replay", "live"):
            a = [(p, y) for p, y, k, _, _ in held if k == kd]
            b = [f for f, h in zip(flat, held) if h[2] == kd]
            if a:
                out["by_kind"][kd] = {"n": len(a), "brier": round(_brier(a), 4), "brier_flat": round(_brier(b), 4),
                                      "said": round(100 * sum(p for p, _ in a) / len(a), 1),
                                      "happened": round(100 * sum(y for _, y in a) / len(a), 1)}
        out["by_book"] = {}
        for f in FAMS:
            a = [(p, y) for p, y, _, k, _ in held if k == f]
            b = [fl for fl, h in zip(flat, held) if h[3] == f]
            if a:
                out["by_book"][f] = {"n": len(a), "brier": round(_brier(a), 4), "brier_flat": round(_brier(b), 4),
                                     "said": round(100 * sum(p for p, _ in a) / len(a), 1),
                                     "happened": round(100 * sum(y for _, y in a) / len(a), 1)}
        per = {}
        for p, y, _, _, key in held:
            per.setdefault(key, []).append((p, y))
        lowv = [v for v in per.values() if min(p for p, _ in v) <= 0.25]
        highv = [v for v in per.values() if max(p for p, _ in v) >= 0.75]
        out["trades"] = len(per)
        out["ever_low"] = {"n": len(lowv), "won": int(sum(v[0][1] for v in lowv))}
        out["ever_high"] = {"n": len(highv), "won": int(sum(v[0][1] for v in highv))}
    out["chips"] = {k: {"n": len(v["card"]), "brier_card": round(_brier(v["card"]), 4) if v["card"] else None,
                        "brier_fixed": round(_brier(v["fixed"]), 4) if v["fixed"] else None,
                        "said_card": round(100 * sum(p for p, _ in v["card"]) / len(v["card"]), 1) if v["card"] else None,
                        "said_fixed": round(100 * sum(p for p, _ in v["fixed"]) / len(v["fixed"]), 1) if v["fixed"] else None,
                        "happened": round(100 * sum(y for _, y in v["card"]) / len(v["card"]), 1) if v["card"] else None}
                    for k, v in chips.items()}
    return out


def fit(trades):
    """the whole table from the stored rows: the model, the chip corrections, each book's record and the proof"""
    trades = [t for t in trades if t.get("fam") in FAMS]
    days = sorted({t["day"] for t in trades})
    books = {}
    for f in FAMS:
        v = [t for t in trades if t["fam"] == f]
        if v:
            books[f] = {"n": len(v), "won": sum(1 for t in v if t["won"])}
    return {"version": 1, "first": days[0] if days else None, "last": days[-1] if days else None, "days": len(days),
            "trades": len(trades), "won": sum(1 for t in trades if t["won"]), "books": books,
            "model": _fit_model(trades),
            "shift": {k: _shift(trades, k, HAPPENED[k]) for k in CHIP_KEYS},
            "proof": _proof(trades)}


def load(path=None):
    """the cached table; {} when the file is missing or unreadable"""
    path = path or PATH
    now = time.monotonic()
    if _cache["path"] == path and _cache["tbl"] is not None and now - _cache.get("at", -1e9) < RECHECK_S:
        return _cache["tbl"]                                    # the live loop asks every step: look at the disk once a minute
    try:
        mt = os.path.getmtime(path)
    except OSError:
        _cache.update(path=path, mtime=None, tbl={}, at=now)
        return {}
    _cache["at"] = now
    if _cache["path"] == path and _cache["mtime"] == mt:
        return _cache["tbl"]
    try:
        with open(path, encoding="utf-8") as f:
            tbl = json.load(f)
    except (OSError, ValueError):
        tbl = {}
    _cache.update(path=path, mtime=mt, tbl=tbl)
    return tbl


def chance(tbl, src, gain_pct, held_s):
    """the held trade's chance of ending in profit now, in 100, with the proof line; None when it cannot be said"""
    fam = family(src)
    model = (tbl or {}).get("model")
    if fam is None or not model or gain_pct is None or held_s is None or held_s < 0:
        return None
    try:
        p = 100.0 * _p(model, _x(fam, gain_pct, max(float(held_s), 1.0) / 60.0))
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    pr = tbl.get("proof") or {}
    bk = (tbl.get("books") or {}).get(fam) or {}
    band = next((r for r in pr.get("table") or () if r["lo"] <= p < r["hi"] or (r["hi"] == 100 and p >= 100)), None)
    # 13 Dec (owner: "the win chance is not being displayed immediately when a live trade is taken"): the first stored
    # reading of a trade is 30 s after entry, so in its first minute the number to show is the book's own counted
    # share of winners. `source` says which of the two `p_show` is; `p` stays the table's own figure throughout.
    book_p = round(100.0 * bk["won"] / bk["n"], 1) if bk.get("n") and bk.get("won") is not None else None
    at_entry = float(held_s) < ENTRY_S and book_p is not None
    return {"p": round(p, 1), "book_n": bk.get("n"), "book_won": bk.get("won"), "book_p": book_p,
            "source": "book record" if at_entry else "in-trade count", "p_show": book_p if at_entry else round(p, 1),
            "band": band and {"lo": band["lo"], "hi": band["hi"], "n": band["n"], "happened": band["happened"]},
            "trades": tbl.get("trades"), "days": tbl.get("days"), "brier": pr.get("brier"), "brier_flat": pr.get("brier_flat")}


def checked_chips(tbl, rc):
    """the reach card's three chips with the counted correction; None when there is no card or no correction"""
    sh = (tbl or {}).get("shift") or {}
    chips = (rc or {}).get("chips")
    p = (rc or {}).get("p") or {}
    if not chips or len(chips) != 3:
        return None
    vals = (("p10", p.get("10")), ("p20", p.get("20")), ("p_stop", rc.get("p_stop_first")))
    out = []
    for (lbl, shown), (k, v) in zip(chips, vals):
        s = sh.get(k)
        if v is None or not s:
            out.append([lbl, shown])
            continue
        out.append([lbl, int(round(100.0 / (1.0 + math.exp(-(_logit(v) + s["d"])))))])
    n = min((sh[k]["n"] for k in ("p10", "p20", "p_stop") if sh.get(k)), default=None)
    if not n:
        return None
    said = "; ".join(f"{nm} it said {sh[k]['said']:.0f} in 100 and {sh[k]['happened']:.0f} happened"
                     for k, nm in (("p10", "+10 %"), ("p20", "+20 %"), ("p_stop", "the stop first")) if sh.get(k))
    note = (f"Checked on {n} taped trades of the account's books ({tbl.get('days')} days): for {said}. "
            "The three chips show the corrected chances; the sentence above is the card as it was written at entry.")
    return {"chips": out, "n": n, "days": tbl.get("days"), "note": note}
