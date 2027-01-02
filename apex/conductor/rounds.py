"""The improvement loop (owner, 28 Dec 2026): one live account, frozen for a round of sessions; a few challengers whose
rules were written down before the round began; a count every night; and a single date on which the result is read.

A round changes nothing by itself. It only counts. At its end it names the challengers that passed EVERY test below;
replacing the live account stays the owner's decision, and the next round starts with whatever is live then.

Counting uses the accounts' own journals through the nightly scorecard: order-book prices less charges, a fresh
Rs 1,00,000 each day, all in. No replay and no taped test enters it.

A new idea never changes a running round: it is added to NEXT, with the day it was proposed, and starts with the
following round. Editing a running round's challengers or tests after its first session is the one thing not to do."""

import hashlib
import json
import os

SESSIONS = 20          # scheduled trading dates, including absent or interrupted sessions
RUNNER_PCT = 20.0      # a trade that returned at least this much: counted beside the tests, never one of them
WARN_LAST = 5          # from this many sessions before the end, the scorecard says if no next round is registered
MIN_DIFFERENT = 8      # a challenger must have differed from the live account on at least this many days
MIN_CLEAN = 15         # of 20: sessions that must be fully recorded for both accounts before a round can name anyone.
                       # Written down before Round 1 began. A round with fewer says "too few clean days", never a pass.


def clean_days(rnd):
    """The clean sessions a round of this length needs (15 of 20, in proportion for another length)."""
    return max(1, -(-rnd["sessions"] * MIN_CLEAN // SESSIONS))

ROUNDS = [
    {
        "name": "Round 1",
        "from": "2026-12-29",
        # Doc 252. A dated interruption of Round 1 only. Preserve the
        # original 20-session target and every old seal. The first session
        # after this date opens a new comparison with the very same books.
        "interrupted_after": "2027-01-01",
        "sessions": SESSIONS,
        "live": "conductor",                # the pair: Pullback first, Opening range second (live since 24 Dec)
        "challengers": [
            "conductor_pp",                 # the pair, Opening range sold on Pullback's exits (+20 %, -10 %, 30 minutes)
            "conductor_p4",                 # the pair, then Leader and Breakout: more trades
            "conductor_pl",                 # the pair, no late Opening range buys
            "conductor_pf",                 # the pair with a +3 % profit floor: the test of "protect the profit"
            "conductor_fd",                 # all pool books plus three bets against the move
        ],
    },
]

# Ideas waiting for the next round: (day proposed, who, what). They get an account and a written rule before it starts.
NEXT = [
    ("2026-12-28", "owner", "S/R extremes paper book, once it has a clean record of its own"),
    ("2026-12-28", "DeepSeek", "count what each gate turned away, using the trades it refused"),
    ("2026-12-28", "Gemini", "one exit idea judged on observed full-size bid peaks, not rule prices"),
]

TESTS = (
    ("days", "differed from the live account on at least %d days" % MIN_DIFFERENT),
    ("better", "better than the live account on more days than worse"),
    ("money", "more money after charges over the round"),
    ("without_best", "still ahead with its best day against the live account left out"),
    ("losing", "no more losing days than the live account"),
    ("profit", "made money itself after charges"),
)


def current(day):
    """Use the same effective calendar as the launcher and nightly review."""
    if not ROUNDS or day < ROUNDS[0]["from"]:
        return None
    from .evolution_round import window
    return window(day)[0]


def shown(day):
    """The round to print on DAY's scorecard: the running one, or before the first begins, that first one (session 0)."""
    return current(day) or (ROUNDS[0] if ROUNDS else None)


def fingerprint(rnd):
    """A short mark of the settings that define the round's accounts (config only, not code). None if it cannot be read."""
    try:
        from apex import config
        names = [rnd["live"]] + list(rnd["challengers"])
        books = sorted(set(getattr(config, "PAIR_BOOKS", ())) | set(getattr(config, "PAIR_P4_BOOKS", ())))
        what = {"pair": {k: getattr(config, k) for k in sorted(dir(config)) if k.startswith("PAIR_")},
                "accounts": {a: config.VARIANTS.get(a) for a in names},
                "books": {b: config.VARIANTS.get(b) for b in books},
                "fixes_from": getattr(config, "LIVE_FIXES_FROM", None), "capital": getattr(config, "START_CAPITAL", None)}
        return hashlib.sha256(json.dumps(what, sort_keys=True, default=repr).encode("utf-8")).hexdigest()[:12]
    except Exception:
        return None


def _stamp_path(data_dir, rnd):
    return os.path.join(data_dir, "conductor", "rounds", rnd["name"].lower().replace(" ", "_") + ".json")


def stamps(data_dir, rnd):
    try:
        with open(_stamp_path(data_dir, rnd), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def stamp(data_dir, rnd, day, mark=None):
    """Called once a night for DAY: keep the settings' mark of the round's first session, and note any later change.
    Returns the record. Never raises; a round that cannot be stamped is still counted."""
    try:
        if day < rnd["from"]:
            return stamps(data_dir, rnd)
        mark = mark or fingerprint(rnd)
        rec = stamps(data_dir, rnd) or {"name": rnd["name"], "first": None, "changes": []}
        if mark is None:
            return rec
        if rec["first"] is None:
            rec["first"] = {"day": day, "mark": mark}
        else:
            last = (rec["changes"] or [rec["first"]])[-1]
            if day <= last["day"] or mark == last["mark"]:
                return rec
            rec["changes"].append({"day": day, "mark": mark})
        from apex import fsutil
        path = _stamp_path(data_dir, rnd)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, indent=1)
        fsutil.replace(path + ".tmp", path)
        return rec
    except Exception:
        return None


def standing(rnd, slim, day, stamped=None):
    """slim: {account: {day: {"net_rs", "trades", "lost", "won", ...}}} as the scorecard holds it.
    Returns the round as counted up to DAY. Nothing here reads a file or decides a trade."""
    live = slim.get(rnd["live"], {})
    days = sorted(d for d in live if rnd["from"] <= d <= day)[:rnd["sessions"]]
    done, of = len(days), rnd["sessions"]
    tot = lambda acct, key: sum(slim.get(acct, {}).get(d, {}).get(key, 0) for d in days)
    live_net = round(tot(rnd["live"], "net_rs"), 2)
    live_losing = sum(1 for d in days if live[d]["net_rs"] < 0)
    runners = lambda acct, ds: sum(1 for d in ds for x in slim.get(acct, {}).get(d, {}).get("rets", ()) if x >= RUNNER_PCT)
    guessed = lambda acct, ds: sum(slim.get(acct, {}).get(d, {}).get("estimated", 0) for d in ds)
    rows = []
    for acct in rnd["challengers"]:
        mine = slim.get(acct, {})
        both = [d for d in days if d in mine]
        diffs = [round(mine[d]["net_rs"] - live[d]["net_rs"], 2) for d in both]
        better, worse = sum(1 for x in diffs if x > 0), sum(1 for x in diffs if x < 0)
        ahead = round(sum(diffs), 2)
        without_best = round(ahead - max(diffs), 2) if diffs else 0.0
        losing = sum(1 for d in both if mine[d]["net_rs"] < 0)
        tests = {"days": better + worse >= MIN_DIFFERENT, "better": better > worse, "money": ahead > 0,
                 "without_best": without_best > 0, "losing": losing <= sum(1 for d in both if live[d]["net_rs"] < 0),
                 "profit": sum(mine[d]["net_rs"] for d in both) > 0}
        rows.append({"account": acct, "days": len(both), "missing_days": done - len(both), "better": better, "worse": worse,
                     "same": len(diffs) - better - worse, "net_rs": round(sum(mine[d]["net_rs"] for d in both), 2),
                     "ahead_rs": ahead, "ahead_without_best_rs": without_best, "losing_days": losing,
                     "trades": sum(mine[d]["trades"] for d in both), "tests": tests,
                     "runners": runners(acct, both), "estimated": guessed(acct, both),
                     "passed": done == of and all(tests.values()) and not (done - len(both))})
    over = done >= of
    lead = max(rows, key=lambda r: r["ahead_rs"], default=None)
    return {"name": rnd["name"], "from": rnd["from"], "sessions": of, "done": done, "over": over,
            "last_day": days[-1] if days else None, "live": rnd["live"], "live_net_rs": live_net,
            "live_losing_days": live_losing, "live_trades": tot(rnd["live"], "trades"), "rows": rows,
            "live_runners": runners(rnd["live"], days), "live_estimated": guessed(rnd["live"], days),
            "rules_changed": [c["day"] for c in (stamped or {}).get("changes", [])],
            "next_registered": any(r["from"] > rnd.get("registration_from", rnd["from"]) for r in ROUNDS),
            "leader": lead["account"] if lead and lead["ahead_rs"] > 0 else None,
            "leader_ahead_rs": lead["ahead_rs"] if lead and lead["ahead_rs"] > 0 else None,
            "passed": [r["account"] for r in rows if r["passed"]] if over else [],
            "next": [list(x) for x in NEXT]}
