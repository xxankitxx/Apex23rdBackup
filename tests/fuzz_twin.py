"""Randomized comparison of the engine account (apex/engine/conductor.Conductor) with its offline twin
(apex/conductor/account_sim.simulate_day). Deterministic for a given seed.

Written on 16 Nov 2026 by a reviewing agent (docs/65 section 11) and kept as a regression harness: it found four
places where the twin and the engine parted, all on the twin's side, and none since they were fixed. Run by
tests/test_twin_fuzz_16nov.py as a separate process (it replaces the weather photograph at import, which no test
process should inherit).

    py -3.13 -B fuzz_twin.py [first_seed] [n_days] [mode]

mode: grid   (default) exits are immediate (paper.close_trade), steps on a 0.5 s / 1 s grid
      pend   the books' exits wait one or two steps for their print (pos["pending"], exit_fill_delay_s on the trade)
      jit    as pend, on irregular microsecond time stamps (what a live clock gives)
      lapse  as grid, and an entry sometimes never fills (the documented "lapsed owner" difference; reported apart)
      dfill  as grid, and the chain's delta may change between the trigger and the fill (reported apart)
Flags are joined with commas: "pend,norefire".
      norefire   a book never fires on the step its own trade closed
      photo      every trigger photograph carries a delta
      wp         the account is the whipsaw shadow account (AdaptiveConductor), the twin gets its offline admit rule
      fixtwin    compare with account_sim_fixed.py (this folder: the twin plus the two fixes this review suggests)
      oldtwin / oldengine   the twin / the engine from before the first review (the harness must see those defects)
A fifth argument "show" reduces one seed to its smallest script and prints both accounts:
    py -3.13 -B fuzz_twin.py 122 1 grid show

What is compared: the account's trades (source book, entry, exit, quantity), the end capital, and the counts of
take-overs and hand-overs. The twin's price_at is the engine's own Conductor._sale_price on the step's quotes.

Result on the repository as of 16 Nov 2026 21:35, after the twin's two fixes: 0 days differ in grid (500 days),
jit,norefire (500), pend,norefire (400), pend,norefire,wp (300) and jit (300). The modes lapse and dfill differ by
design (an entry that never fills leaves no trade for the twin; the delta at the trigger against the delta at the fill).

Nothing under the repository is written: APEX_DATA points at a temporary folder and the Conductor has log_dir="".
"""
import json
import os
import random
import sys
from datetime import datetime

import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="apex_fuzz_twin_")     # nothing is written under the repository
os.environ.pop("APEX_POOL_ASOF", None)
sys.path.insert(0, os.path.dirname(HERE))

from apex import config  # noqa: E402
from apex.conductor import account_sim as sim  # noqa: E402
from apex.engine import conductor as cond, paper, rules  # noqa: E402

from apex.engine import weather as _weather  # noqa: E402

# The trigger photograph is replaced by a made-up one right after paper.request_entry (as the repository's tests do),
# so the real photograph is not taken: a third of the run time for a value that is thrown away.
_weather.photo = lambda *a, **k: None

import importlib.util  # noqa: E402

SCRATCH = os.environ.get("APEX_FUZZ_OLD", "")         # a folder with the pre-review files, for oldtwin / oldengine / fixtwin


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def twin_for(mode):
    """The twin a run compares with: the repository's, the one from before the review (oldtwin: the harness must see
    the defects the review fixed), or a copy with this review's two suggested fixes (fixtwin)."""
    if "oldtwin" in mode:
        return _load("account_sim_before", os.path.join(SCRATCH, "account_sim_before_review.py"))
    if "fixtwin" in mode:
        return _load("account_sim_fixed", os.path.join(SCRATCH, "account_sim_fixed.py"))
    return sim


def engine_for(mode):
    if "oldengine" in mode:
        return _load("apex.engine.conductor_before", os.path.join(SCRATCH, "conductor_before_review.py"))
    return cond


DAY = os.environ.get("APEX_FUZZ_DAY", "2026-11-17")
BASE = datetime.fromisoformat(DAY + "T10:30:00").replace(tzinfo=config.IST).timestamp()
STALE = config.EXIT_QUOTE_STALE_S
KEYS = [f"NIFTY|OPT|{DAY}|25000|CE", f"NIFTY|OPT|{DAY}|25000|PE", f"NIFTY|OPT|{DAY}|25100|CE", f"NIFTY|OPT|{DAY}|24900|PE"]

REG = {
    "R-P": {"id": "R-P", "allow_all": [{"factor": "px_ok", "op": ">=", "line": 0.5}]},                    # a photograph item
    "R-V": {"id": "R-V", "block_any": [[{"factor": "veto", "op": ">=", "line": 0.5}]]},                   # a photograph veto
    "R-D": {"id": "R-D", "block_any": [[{"factor": "acct_losses_today", "op": ">=", "line": 1}]]},        # the account's day
    "R-D2": {"id": "R-D2", "block_any": [[{"factor": "acct_losses_today", "op": ">=", "line": 2}]]},
    "R-N": {"id": "R-N", "allow_all": [{"factor": "acct_n_today", "op": ">=", "line": 1}]},               # no before a sale, yes after
    "R-I": {"id": "R-I", "allow_all": [{"factor": "acct_idle_min", "op": ">=", "line": 0.05}]},           # 3 s idle
    "R-S": {"id": "R-S", "block_any": [[{"factor": "acct_last_same_side_lost", "op": ">=", "line": 0.5}]]},
    "R-G": {"id": "R-G", "block_any": [[{"factor": "gveto", "op": ">=", "line": 0.5}]]},                  # a live guard
}
MAIN_RULES = [None, None, "R-P", "R-V", "R-D", "R-D2", "R-N", "R-S"]
FILL_RULES = [None, None, "R-P", "R-V", "R-D", "R-I", "R-S"]


def grid(x):
    return round(round(x / 0.05) * 0.05, 2)


def make_day(seed, mode="grid"):
    """The whole script of one day, from the seed alone."""
    R = random.Random(seed)
    dt = R.choice([0.5, 1.0])
    n = R.randint(40, 110)
    t0 = BASE + R.choice([0.0, 0.25, 600.0, 7200.5])
    names = ["M1", "M2", "F1"] + (["F2"] if R.random() < 0.6 else [])
    order = names[:]
    R.shuffle(order)                                        # the engine's book order is not the pool's
    pool = {"entries": [
        {"book": "M1", "rule": R.choice(MAIN_RULES), "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1},
        {"book": "M2", "rule": R.choice(MAIN_RULES), "standing": "low", "ret_per_trade": 2.0, "from": "2026-11-01", "tier": 1},
        {"book": "F1", "rule": R.choice(FILL_RULES), "standing": "low", "ret_per_trade": 9.0, "from": "2026-11-01", "tier": 2}]}
    if "F2" in names:
        pool["entries"].append({"book": "F2", "rule": R.choice(FILL_RULES), "standing": R.choice(["low", "full"]),
                                "ret_per_trade": 3.0, "from": "2026-11-01", "tier": 2})
    if R.random() < 0.25:
        pool["guards"] = [{"rule": "R-G", "tier": R.choice([1, 2]), "from": "2026-11-01"}]
    times, t = [], t0
    for _ in range(n + 8):
        times.append(t)
        t = t + dt + (round(R.uniform(-0.04, 0.04), 6) if "jit" in mode.split(",") else 0.0)
    # prices: a walk on the 0.05 grid for each contract
    px = {k: grid(R.uniform(90.0, 160.0)) for k in KEYS}
    rows = []
    for i in range(n + 8):
        step = {}
        for k in KEYS:
            px[k] = max(40.0, grid(px[k] * (1.0 + R.gauss(0.0, 0.012))))
            u = R.random()
            bid = grid(px[k] - R.choice([0.05, 0.1, 0.5, 1.5])) if u < 0.8 else (None if u < 0.9 else 0.0)
            age = 0.2 if R.random() < 0.72 else R.choice([STALE + 0.5, STALE + 30.0, STALE, 0.45, None])
            dl = R.choice([0.55, 0.55, 0.6, 0.53, 0.52, 0.519, 0.47, None, float("nan")])
            step[k] = {"ltp": px[k], "bid": bid, "age": age, "delta": dl}
        rows.append(step)
    R2 = random.Random(seed * 7919 + 13)                    # a second stream: older seeds keep their scripts
    for step in rows:
        for k in KEYS:
            if R2.random() < 0.06:
                step[k]["bid"] = grid(step[k]["ltp"] * R2.choice([0.3, 0.49, 0.5, 1.02]))   # a junk bid, the edge, a bid over the last price
    p_fire = R.choice([0.06, 0.12, 0.2])
    p_exit = R.choice([0.08, 0.15, 0.3])
    acts = []                                               # per step, per book: the draws the book consumes
    for i in range(n):
        acts.append({b: {"fire": R.random() < p_fire, "exit": R.random() < p_exit, "refire": R.random() < 0.3,
                         "key": R.choice(KEYS), "wdelta": R.choice(["chain", "chain", "none", "low", "ok", "nan", "nophoto"]),
                         "px_ok": R.choice([1.0, 1.0, 1.0, 0.0, None]), "veto": R.choice([0.0, 0.0, 0.0, 1.0, None]),
                         "gveto": R.choice([0.0, 0.0, 0.0, 1.0]), "xdelay": R.choice([1, 1, 2]), "timed": R.random() < 0.2,
                         "lapse": R.random() < 0.15, "fdelay": R.choice([1, 1, 1, 2, 2, 3])} for b in names})
    return {"seed": seed, "mode": mode, "dt": dt, "n": n, "times": times, "rows": rows, "acts": acts, "names": names,
            "order": order, "pool": pool}


KEEP = object()


def opt_row(day, i, key, fresh=None):
    """fresh: {key: delta} for the contracts whose print is due on this step (a waiting entry fills there). The quote
    is then fresh, and (except in mode dfill) the delta is the one the chain showed at the trigger, so the twin's
    "delta at the fill" equals the engine's "delta at the trigger" when the photograph has none."""
    r = day["rows"][i][key]
    parts = key.split("|")
    f = (fresh or {}).get(key)
    age, dl = r["age"], r["delta"]
    if f:
        age = 0.2 if f[0] == "fresh" else STALE + 3.0       # the fill step prints; the steps before it are silent
        dl = dl if f[1] is KEEP else f[1]
    return {"key": key, "id": KEYS.index(key) + 1, "strike": float(parts[3]), "rr": parts[4], "expiry": parts[2],
            "ltp": r["ltp"], "bid": r["bid"], "ask": grid(r["ltp"] + 0.5), "age": age, "delta": dl, "iv": 14.0}


def ctx_at(day, i, fresh=None):
    t = day["times"][i]
    opts = [opt_row(day, i, k, fresh) for k in KEYS]
    return {"now_s": t, "now_dt": datetime.fromtimestamp(t, config.IST), "fut": 25010.0, "fut_mid": None, "spot": 25005.0,
            "advisors": {}, "episode": None, "domino": {}, "regime": {}, "by_key": {o["key"]: o for o in opts}}


def run_engine(day, drop=None, trace=False):
    """Play the day through the real paper functions and Conductor.step. drop: a set of (step, book, kind) actions to
    leave out (the reducer). Returns the engine's account, the books' trades, the events and the situations reached."""
    mode, names = set(day["mode"].split(",")), day["names"]
    drop = drop or set()
    bs = {b: paper.Book(b, config.VARIANTS["spot_dc12_t12"], DAY) for b in names}
    bs["conductor"] = paper.Book("conductor", config.VARIANTS["conductor"], DAY)
    eng_mod = engine_for(mode)
    if "wp" in mode:                                        # a shadow account: two losses on opposite sides, then a pause
        c = eng_mod.AdaptiveConductor(DAY, day["order"] + ["conductor"], "whipsaw", "conductor_wp60", pool=day["pool"], log_dir="")
    else:
        c = eng_mod.Conductor(DAY, day["order"] + ["conductor"], pool=day["pool"], log_dir=day.get("log_dir", ""))
    cb = bs["conductor"]
    events, sit, done = [], {}, []
    real_log = c._log

    def cap(ctx, event, **kw):
        events.append((ctx["now_s"], event, kw))
        return real_log(ctx, event, **kw)
    c._log = cap

    def hit(k):
        sit[k] = sit.get(k, 0) + 1
    tier = {m["book"]: cond.tier_of(m) for m in c.members}
    fresh_at = {}                                           # step -> keys that must print (a fill is due there)
    stale_ctx = {}                                          # step -> the ctx the account saw
    last_filler_exit = None
    n = day["n"]
    for i in range(n + 8):
        wind = i >= n                                       # the wind-down: no new trigger, everything closes
        ctx = ctx_at(day, i, fresh_at.get(i))
        now = ctx["now_s"]
        fired_now, closed_now, filled_now = [], [], []
        for b in names:
            a = day["acts"][i][b] if not wind else {"fire": False, "exit": True, "refire": False, "xdelay": 1, "timed": True,
                                                    "lapse": False}
            book = bs[b]
            # 1. the exit of a held position (check_exit comes first in the engine)
            if book.pos and book.pos["t_in"] < now:
                pos = book.pos
                o = ctx["by_key"][pos["key"]]
                if pos.get("pending"):
                    if now >= pos["pending"]["fill_at"] and (i, b, "exit") not in drop:
                        pend = pos.pop("pending")
                        pos["exit_fill_delay_s"] = round(now - pend["since"], 2)      # as paper.check_exit writes it
                        pos["exit_trigger_px"] = pend.get("trigger_px")
                        paper.close_trade(book, ctx, float(o["ltp"]), pend["reason"], o)
                        closed_now.append(b)
                elif (a["exit"] or wind) and (i, b, "exit") not in drop:
                    if (mode & {"pend", "jit"}) and not a["timed"] and not wind:
                        k = min(i + a["xdelay"], n + 6)
                        pos["pending"] = {"reason": "STOP (made up)", "since": now, "trigger_px": o["ltp"],
                                          "fill_at": day["times"][k]}
                        hit("book exit requested, waits for its print")
                    else:
                        paper.close_trade(book, ctx, float(o["ltp"]), "TIME (made up)" if a["timed"] else "STOP (made up)", o)
                        closed_now.append(b)
            # 2. a waiting entry fills on the first print after its trigger
            pe = book.ctl.get("pending_entry")
            if pe and pe["t"] < now:
                if pe.get("_lapse"):
                    if now - pe["t"] > config.ENTRY_FILL_MAX_S:
                        paper.try_fill_entry(book, ctx)                               # lapses: no print within the window
                else:
                    got, _why = paper.try_fill_entry(book, ctx)
                    if got:
                        filled_now.append(b)
            # 3. a new trigger (a book may fire on the step its trade closed)
            can = book.pos is None and not book.ctl.get("pending_entry") and not wind
            if can and a["fire"] and (b not in closed_now or (a["refire"] and "norefire" not in mode))                     and (i, b, "fire") not in drop:
                key = a["key"]
                o = dict(ctx["by_key"][key])
                paper.request_entry(book, ctx, o, f"made up {b}")
                w = {"px_ok": a["px_ok"], "veto": a["veto"], "gveto": a["gveto"], "premium": o["ltp"]}
                wd = a["wdelta"]
                if wd == "chain":
                    w["delta"] = o["delta"]
                elif wd == "low":
                    w["delta"] = 0.45
                elif wd == "ok":
                    w["delta"] = -0.58
                elif wd == "nan":
                    w["delta"] = float("nan")
                if "photo" in mode and (w.get("delta") is None or wd == "nophoto"):
                    w["delta"], wd = 0.55, "ok"                                       # flag photo: the photograph always has one
                sign = -1.0 if key.endswith("PE") else 1.0
                if w.get("delta") is not None:
                    w["delta"] = sign * abs(w["delta"])
                book.ctl["pending_entry"]["weather_trig"] = None if wd == "nophoto" else w
                if "lapse" in mode and a["lapse"]:
                    book.ctl["pending_entry"]["_lapse"] = True
                else:
                    fd = a["fdelay"] if (day["dt"] * a["fdelay"] <= 2.0) else 1          # the option's first print after the trigger
                    dkeep = KEEP if "dfill" in mode else o["delta"]
                    for j in range(1, fd):
                        f = fresh_at.setdefault(i + j, {})
                        f[key] = ["fresh" if (key in f and f[key][0] == "fresh") else "silent", dkeep]
                    fresh_at.setdefault(i + fd, {})[key] = ["fresh", dkeep]
                fired_now.append(b)
        # ── which situation is this step, seen from the account BEFORE it steps ──
        own = cb.ctl.get("owner")
        mains = [b for b in fired_now if tier[b] == 1]
        if len(fired_now) >= 2:
            hit("several books fire on one step")
        if len(mains) >= 2:
            hit("two main-family books fire on one step")
        if mains and len(fired_now) > len(mains):
            hit("a main-family and a filler book fire on one step")
        held_src = cb.pos.get("src") if cb.pos else None
        if mains:
            if own and int(own.get("tier") or 1) >= 2:
                if own["book"] in filled_now:
                    hit("main-family trigger on the filler's fill step")
                elif bs[own["book"]].ctl.get("pending_entry"):
                    hit("main-family trigger while the filler waits for its fill")
                else:
                    hit("main-family trigger on the step the filler's entry lapsed")
            elif cb.pos and cond.tier_of(cb.pos) >= 2:
                if held_src in closed_now:
                    hit("main-family trigger on the filler's exit step")
                else:
                    hit("main-family trigger during the filler's trade")
                    o = ctx["by_key"][cb.pos["key"]]
                    if o["age"] is None or o["age"] > STALE:
                        hit("... with a stale quote on the held option")
                    if not o["bid"]:
                        hit("... with no bid on the held option (sale at the last price)")
                    elif o["bid"] < 0.5 * o["ltp"]:
                        hit("... with a junk bid under half the last price on the held option")
                    elif o["bid"] > o["ltp"]:
                        hit("... with the bid above the last price on the held option")
                    if bs[held_src].pos and bs[held_src].pos.get("pending"):
                        hit("... while the filler's own exit is in flight")
                        if bs[held_src].pos["pending"]["since"] == now:
                            hit("... on the very step the filler's exit was requested")
            elif cb.pos:
                hit("main-family trigger while the account holds a main-family trade")
            elif own:
                hit("main-family trigger while a main-family entry waits")
            elif last_filler_exit is not None and i - last_filler_exit == 1:
                hit("main-family trigger one step after the filler's exit")
            else:
                hit("main-family trigger with the account flat")
        if fired_now and not mains and own is None and cb.pos is None:
            hit("filler trigger with the account flat")
        for b in fired_now:
            pe = bs[b].ctl["pending_entry"]
            w = pe.get("weather_trig")
            d = (w or {}).get("delta")
            if d is None:
                d = ctx["by_key"][pe["key"]]["delta"]
                hit("trigger with no delta in the photograph")
            if d is not None and d == d and abs(d) < 0.52:
                hit("trigger with |delta| under 0.52")
        stale_ctx[i] = ctx
        was_filler = bool(cb.pos and cond.tier_of(cb.pos) >= 2)
        n_ev = len(events)
        res = c.step(cb, bs, ctx)
        if trace:
            done.append((i, round(now - day["times"][0], 3), fired_now, filled_now, closed_now,
                         [(e, {k: v for k, v in kw.items() if k in ("book", "to", "by", "why", "exit")}) for _t, e, kw in events[n_ev:]],
                         res[0] if res else None))
        if was_filler and cb.pos is None:
            last_filler_exit = i
        new = [e for _t, e, _k in events[n_ev:]]
        if ("takeover" in new or "handover" in new) and cb.ctl.get("owner") and hasattr(c, "_sale_price"):
            ow = cb.ctl["owner"]
            m_ = next(m for m in c.members if m["book"] == ow["book"])
            pe_ = bs[ow["book"]].ctl.get("pending_entry")
            if pe_ and c._check(m_, pe_, cb, bs, ctx, REG) is not None and "takeover" in new:
                hit("take-over whose trigger its own rule would refuse AFTER the sale (asked once, before it)")
            others = [b for b in fired_now if b != ow["book"]]
            if others:
                hit("take-over or hand-over with another trigger on the same step")
        for _t, e, kw in events[n_ev:]:
            if e in ("takeover", "handover", "takeover_skipped", "rule_block", "lost_priority", "occupied", "pending", "release"):
                hit("engine event: " + e)
    assert cb.pos is None and not cb.ctl.get("owner"), "the account did not end flat"
    assert all(bs[b].pos is None and not bs[b].ctl.get("pending_entry") for b in names), "a book did not end flat"
    return {"c": c, "cb": cb, "bs": bs, "events": events, "sit": sit, "ctx": stale_ctx, "trace": done}


def run_twin(day, eng):
    c = eng["c"]
    by_t = {day["times"][i]: i for i in eng["ctx"]}

    def price_at(held, when):
        i = by_t[when]
        if not hasattr(c, "_sale_price"):                                 # the engine from before the review: the last price
            o = eng["ctx"][i]["by_key"][held["key"]]
            return float(o["ltp"]) if (o.get("ltp") and o.get("age") is not None and o["age"] <= STALE) else None
        return c._sale_price(eng["ctx"][i], {"key": held["key"]})[0]      # what the engine's own function gives there
    books = {b: {"trades": eng["bs"][b].trades} for b in day["names"]}
    order = {b: i for i, b in enumerate(day["order"] + ["conductor"])}
    mode = set(day["mode"].split(","))
    adm = cond.offline_admit("whipsaw") if "wp" in mode else None
    return twin_for(mode).simulate_day(DAY, books, c.members, order, reg=REG, price_at=price_at, guards=c.guards, admit=adm)


def compare(day, eng, off):
    cb = eng["cb"]
    a = [(t["src"], t["entry"], t["exit"], t["qty"]) for t in cb.trades]
    b = [(t["src"], t["entry"], t["exit"], t["qty"]) for t in off["trades"]]
    ev = [e for _t, e, _k in eng["events"]]
    diffs = []
    off["counts"].setdefault("handover", 0)
    if a != b:
        diffs.append("trades")
    if abs(cb.capital - off["capital_end"]) > 0.005:
        diffs.append("capital")
    if ev.count("takeover") != off["counts"]["takeover"]:
        diffs.append("takeover count")
    if ev.count("handover") != off["counts"]["handover"]:
        diffs.append("handover count")
    return diffs, a, b


def one(seed, mode, drop=None, trace=False):
    day = make_day(seed, mode)
    real = rules.register_rules
    rules.register_rules = lambda path=None: REG
    try:
        eng = run_engine(day, drop, trace)
        off = run_twin(day, eng)
    finally:
        rules.register_rules = real
    diffs, a, b = compare(day, eng, off)
    return day, eng, off, diffs, a, b


def actions(day, eng):
    """Every book action the engine run actually performed, as (step, book, kind): what the reducer may drop."""
    out = set()
    t_i = {t: i for i, t in enumerate(day["times"])}
    for b in day["names"]:
        for t in eng["bs"][b].trades:
            out.add((t_i[t.get("trigger_t", t["t_in"])], b, "fire"))
    return sorted(out)


def reduce(seed, mode):
    """Drop triggers one at a time while the day still mismatches: the smallest script that still shows it."""
    drop = set()
    day, eng, off, diffs, a, b = one(seed, mode)
    if not diffs:
        return None
    changed = True
    while changed:
        changed = False
        for act in actions(day, eng):
            if act in drop:
                continue
            try:
                d2, e2, o2, df2, a2, b2 = one(seed, mode, drop | {act})
            except AssertionError:
                continue
            if df2:
                drop.add(act)
                day, eng, off, diffs, a, b = d2, e2, o2, df2, a2, b2
                changed = True
    return drop


def show(seed, mode, drop=None):
    day, eng, off, diffs, a, b = one(seed, mode, drop, trace=True)
    print(f"seed {seed} mode {mode} dt {day['dt']} members {[(m['book'], m.get('rule'), cond.tier_of(m)) for m in eng['c'].members]}"
          f" guards {eng['c'].guards}")
    print(" differs in:", diffs)
    for row in eng["trace"]:
        if row[2] or row[3] or row[4] or row[5] or row[6]:
            print("  step", row[0], "t+%s" % row[1], "fired", row[2], "filled", row[3], "closed", row[4], "account:", row[5], "->", row[6])
    print(" engine account:", a, "capital", eng["cb"].capital)
    print(" twin account  :", b, "capital", off["capital_end"], "counts", {k: v for k, v in off["counts"].items() if v})
    print(" twin log:", [(round(x["t"] - day["times"][0], 3), x["event"], x.get("book"), x.get("to"), (x.get("why") or "")[:60]) for x in off["log"]])
    for bk in day["names"]:
        print("  book", bk, [(round(t.get("trigger_t", t["t_in"]) - day["times"][0], 3), round(t["t_in"] - day["times"][0], 3),
                              round(t["t_out"] - day["times"][0], 3), t["key"][-8:], t["entry"], t["exit"], t.get("exit_fill_delay_s"))
                             for t in eng["bs"][bk].trades])


def main(argv):
    first = int(argv[1]) if len(argv) > 1 else 1
    n = int(argv[2]) if len(argv) > 2 else 2000
    mode = argv[3] if len(argv) > 3 else "grid"
    if len(argv) > 4 and argv[4] == "show":
        drop = reduce(first, mode)
        show(first, mode, drop)
        return
    sit, bad, n_tr, n_days_tr = {}, [], 0, 0
    kinds = {}
    for seed in range(first, first + n):
        day, eng, off, diffs, a, b = one(seed, mode)
        for k, v in eng["sit"].items():
            sit[k] = sit.get(k, 0) + v
        sit.setdefault("days", 0)
        sit["days"] += 1
        n_tr += len(a)
        if diffs:
            bad.append(seed)
            kinds[",".join(diffs)] = kinds.get(",".join(diffs), 0) + 1
            if not any(e == "release" for _t, e, _k in eng["events"]):
                sit["differing days with NO released (lapsed) owner"] = sit.get("differing days with NO released (lapsed) owner", 0) + 1
    print(f"mode {mode}: {n} days (seeds {first}..{first + n - 1}), {n_tr} account trades, {len(bad)} day(s) differ")
    print("kinds of difference:", kinds)
    print("first differing seeds:", bad[:40])
    for k in sorted(sit):
        print(f"  {sit[k]:7d}  {k}")
    return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv) else 0)
