"""The checked record shown with each trade (1 Dec 2026 night, docs/123).

Owner: "Have you verified how the probability calculations were correct/incorrect? What probability trades always
have won? Mention such things when giving a trade."

The system states several numbers at an entry (the conviction score, the reach card's chances, the forecast brain's
chance that the target comes first). research/losers/prob.py set each against what the trades then did: none has a
band that always won, the score does not tell winners from losers, the reach card orders the leader's trades
roughly right, the forecast number shows a weak lean on the live trades. So the card does not print a promise: it
prints the RECORD, counted from the live trades of the same book with the same reading.

    build(paper_dir, out)     offline (the nightly; a 44 MB file a day): counts the record from data/paper/<day>.json
    line(pos, src)            at an entry: one sentence from the cached record; None when there is nothing to say
A dict lookup at the entry; nothing here is read for a decision.

    py -3.13 -m apex.engine.track            -> data/learning/prob_record.json"""
import glob
import json
import os

from .. import book_names, config

PATH = os.path.join(config.LEARN_DIR, "prob_record.json")
PT_CUT = 0.45            # forecast brain: chance of the target first; the one split looked at on the live trades
P20_CUTS = (30.0, 50.0)  # reach card: stated chance of +20 % before the stop
SCORE_CUT = 70.0
MIN_N = 5
# 1 Dec late night (owner: "Yes, show both"; research/losers/entry1.py, entry3.py): two readings whose record is shown,
# neither proven and neither read for a decision. SKEW: the put 100 points out is dearer than the call 100 points
# out by more than SKEW_CUT IV points (weather item rr100; the middle value of the leader's replayed trades).
# AGREE: all seven "with the trade" readings agree (the trades that did worst on both samples).
SKEW_CUT = 0.06
AGREE = (lambda w: (w.get("hw_n_with") or 0) >= 8, lambda w: (w.get("breadth900_dir") or 0) > 0,
         lambda w: (w.get("bn300") or 0) > 0, lambda w: (w.get("bn_minus_nifty300") or 0) >= 0,
         lambda w: bool(w.get("regime_with")), lambda w: bool(w.get("vwap_side_with")),
         lambda w: (w.get("day_move") or 0) > 0)
_cache = {"path": None, "mtime": None, "rec": None}


def bands(t):
    """the reading bands of one trade or position: {'fc': 'hi'|'lo', 'p20': 'lo'|'mid'|'hi', 'score': 'hi'|'lo',
    'skew': 'puts'|'calls', 'agree': 'all'|'some'}."""
    out = {}
    fc = t.get("fc") or {}
    if isinstance(fc.get("pT"), (int, float)):
        out["fc"] = "hi" if fc["pT"] >= PT_CUT else "lo"
    cv = t.get("conviction") or {}
    if isinstance(cv.get("p_20"), (int, float)):
        out["p20"] = "lo" if cv["p_20"] < P20_CUTS[0] else "mid" if cv["p_20"] < P20_CUTS[1] else "hi"
    if isinstance(cv.get("score"), (int, float)):
        out["score"] = "hi" if cv["score"] >= SCORE_CUT else "lo"
    w = t.get("weather_trig")
    if isinstance(w, dict):
        if isinstance(w.get("rr100"), (int, float)):
            out["skew"] = "puts" if w["rr100"] > SKEW_CUT else "calls"
        if "hw_n_with" in w and "regime_with" in w:
            out["agree"] = "all" if all(f(w) for f in AGREE) else "some"
    return out


def _add(c, t):
    r = float(t["ret_pct"])
    c["n"] += 1; c["won"] += r > 0; c["sum"] += r
    try:
        if t.get("peak_bid") and t.get("entry"):
            c["pk_n"] += 1; c["r20"] += float(t["peak_bid"]) / float(t["entry"]) - 1.0 >= 0.20
    except (TypeError, ValueError):
        pass


def build(paper_dir=None, out=None, before=None, books=None):
    """Count the record from the live paper files (days before `before`, if given). Returns the record."""
    paper_dir = config.PAPER_DIR if paper_dir is None else paper_dir
    out = PATH if out is None else out
    rec = {"version": 1, "days": [], "books": {}}
    for p in sorted(glob.glob(os.path.join(paper_dir, "20??-??-??.json"))):
        day = os.path.basename(p)[:10]
        if before and day >= before:
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                J = json.load(fh)
        except (OSError, ValueError):
            continue
        rec["days"].append(day)
        for name, b in J.items():
            if not isinstance(b, dict) or not isinstance(b.get("trades"), list) or name.startswith("conductor") or name == "RAW":
                continue
            if books is not None and name not in books:
                continue
            for t in b["trades"]:
                if t.get("exit") is None or t.get("ret_pct") is None:
                    continue
                B = rec["books"].setdefault(name, {})
                for key in ["all"] + [f"{k}:{v}" for k, v in bands(t).items()]:
                    _add(B.setdefault(key, {"n": 0, "won": 0, "sum": 0.0, "pk_n": 0, "r20": 0}), t)
    for B in rec["books"].values():
        for c in B.values():
            c["won"] = int(c["won"]); c["r20"] = int(c["r20"]); c["sum"] = round(c["sum"], 2)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    from .. import fsutil
    fsutil.replace(tmp, out)
    return rec


def load(path=None):
    path = PATH if path is None else path
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return None
    if _cache["path"] != path or _cache["mtime"] != mt:
        try:
            with open(path, encoding="utf-8") as fh:
                _cache.update(path=path, mtime=mt, rec=json.load(fh))
        except (OSError, ValueError):
            _cache.update(path=path, mtime=mt, rec=None)
    return _cache["rec"]


def _say(c):
    return f"{c['n']} trades, {round(100.0 * c['won'] / c['n'])} % won, average {c['sum'] / c['n']:+.1f} %"


def line(pos, src=None, rec=None):
    """One sentence for the entry card, or None. pos: the position (its conviction and fc as stated at the entry)."""
    try:
        rec = load() if rec is None else rec
        src = src or pos.get("src")
        B = ((rec or {}).get("books") or {}).get(src)
        if not B or not B.get("all") or B["all"]["n"] < MIN_N:
            return None
        last = (rec.get("days") or ["?"])[-1]
        s = f"Checked record, live trades of {book_names.short(src)} to {last}: {_say(B['all'])}."
        bd = bands(pos)
        fc, cv = pos.get("fc") or {}, pos.get("conviction") or {}
        if "fc" in bd:
            c = B.get(f"fc:{bd['fc']}"); o = B.get("fc:lo" if bd["fc"] == "hi" else "fc:hi")
            where = f"{PT_CUT * 100:.0f} % or more" if bd["fc"] == "hi" else f"under {PT_CUT * 100:.0f} %"
            if c and c["n"] >= MIN_N:
                s += f" Forecast says target first {fc['pT'] * 100:.0f} %: with {where}, {_say(c)}"
                s += (f" (the other side: {_say(o)})." if o and o["n"] >= MIN_N else ".")
            else:
                s += f" Forecast says target first {fc['pT'] * 100:.0f} %: too few trades with {where} to say ({c['n'] if c else 0})."
        elif "p20" in bd:
            c = B.get(f"p20:{bd['p20']}")
            where = {"lo": f"under {P20_CUTS[0]:.0f} %", "mid": f"{P20_CUTS[0]:.0f} to {P20_CUTS[1]:.0f} %", "hi": f"{P20_CUTS[1]:.0f} % or more"}[bd["p20"]]
            if c and c["n"] >= MIN_N:
                s += f" Reach card says {cv['p_20']:.0f} % for +20 %: with {where} stated, {_say(c)}"
                s += (f", {round(100.0 * c['r20'] / c['pk_n'])} % reached +20 %." if c["pk_n"] >= MIN_N else ".")
            else:
                s += f" Reach card says {cv['p_20']:.0f} % for +20 %: too few trades with {where} stated to say ({c['n'] if c else 0})."
        if "skew" in bd:
            c = B.get(f"skew:{bd['skew']}"); o = B.get("skew:calls" if bd["skew"] == "puts" else "skew:puts")
            what, other = ("puts dearer than calls", "calls dearer") if bd["skew"] == "puts" else ("calls dearer than puts", "puts dearer")
            if c and c["n"] >= MIN_N:
                s += f" Skew, {what}: {_say(c)}" + (f" ({other}: {_say(o)})." if o and o["n"] >= MIN_N else ".")
            else:
                s += f" Skew, {what}: too few trades to say ({c['n'] if c else 0})."
        if "agree" in bd:
            c = B.get(f"agree:{bd['agree']}"); o = B.get("agree:some" if bd["agree"] == "all" else "agree:all")
            what, other = ("All 7 trend readings agree", "not all") if bd["agree"] == "all" else ("Not all 7 trend readings agree", "all 7")
            if c and c["n"] >= MIN_N:
                s += f" {what}: {_say(c)}" + (f" ({other}: {_say(o)})." if o and o["n"] >= MIN_N else ".")
            else:
                s += f" {what}: too few trades to say ({c['n'] if c else 0})."
        return s + " No reading has always won."
    except Exception:
        return None


if __name__ == "__main__":
    r = build()
    print(f"{PATH}: {len(r['days'])} days, {len(r['books'])} books")
