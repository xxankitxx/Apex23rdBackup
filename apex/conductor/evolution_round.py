"""Forward-only, non-overlapping comparisons. No signals, orders, or changes to routing.

The launcher takes a version stamp before the market. Everything else runs in the
after-close scorecard process. An incomplete session uses its scheduled slot and
cannot be removed to obtain a better result.
"""
from datetime import date, timedelta
import ast
import hashlib
import json
import os
from pathlib import Path

from apex import book_names, fsutil
from . import rounds


def folder(data):
    return Path(data) / "conductor" / "evolution"


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    fsutil.write_text(str(path), text + "\n", tmp=str(path) + f".{os.getpid()}.tmp", fsync=True)


def read(path):
    try:
        with path.open(encoding="utf-8") as f:
            value = json.load(f)
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def window(day, register=None, session=None):
    """First session after 20 starts the next unchanged comparison unless explicitly registered.

    Dates come from the local trading calendar, not from successful trades or available files.
    An explicit, prospectively registered change takes precedence at the next boundary.
    """
    register = rounds.ROUNDS if register is None else register
    if session is None:
        from apex import config
        session = config.is_trading_day
    end = date.fromisoformat(day)
    if not register:
        raise ValueError("No registered improvement round")
    sources = sorted(register, key=lambda x: x["from"])
    start = date.fromisoformat(sources[0]["from"])
    spec = dict(sources[0])
    seen, number, used = [], 1, sources[0]["from"]
    while start <= end:
        d = start.isoformat()
        if session(start):
            if len(seen) == spec["sessions"]:
                number += 1
                # A successor dated on a holiday or inside a running round starts at the next
                # boundary. It never cuts a round short and never stops the nightly count.
                candidate = next((r for r in reversed(sources) if used < r["from"] <= d), None)
                if candidate:
                    used = candidate["from"]
                    spec = dict(candidate, **{"from": d})
                else:
                    spec = dict(spec, **{"from": d, "name": f"Round {number}", "continuation": True})
                seen = []
            seen.append(d)
        start += timedelta(days=1)
    return spec, seen


def register_notes(day, register=None, session=None):
    """Say in advance when a registered successor will really start, if not on its own date."""
    register = rounds.ROUNDS if register is None else register
    if session is None:
        from apex import config
        session = config.is_trading_day
    try:
        spec, seen = window(day, register, session)
    except ValueError:
        return []
    first = min(r["from"] for r in register)
    later = sorted(r["from"] for r in register if r["from"] > max(day, first))
    if not later:
        return []
    cursor, left = date.fromisoformat(day), spec["sessions"] - len(seen) + 1
    for _ in range(800):
        cursor += timedelta(days=1)
        left -= int(bool(session(cursor)))
        if not left:
            break
    else:
        return []
    boundary = cursor.isoformat()
    name = next(r.get("name", "The next round") for r in register if r["from"] == later[0])
    if later[0] > boundary:
        return [f"{name} is dated {later[0]}, after the next start on {boundary}. The same challengers run again first."]
    if later[0] != boundary:
        return [f"{name} is dated {later[0]}. It will start on {boundary}, the first session after this round."]
    return []


def manifest(spec, root=None):
    """Hash the code and settings that decide a trade. Dynamic quotes and daily fit files stay out.

    The review, the scorecard, the launcher and the screen are deliberately left out: mending
    how a result is counted or shown must not throw away the sessions already counted. Line
    endings are ignored, so a git checkout that rewrites them does not look like a rule change.
    """
    root = Path(root or Path(__file__).resolve().parents[2])
    paths = [root / p for p in ("apex/config.py", "apex/engine_main.py", "apex/greeks.py",
             "apex/conductor/rounds.py", "apex/rules/register.json", "apex/rules/pool.json")]
    for package in ("apex/engine", "apex/quant", "apex/predict"):
        paths.extend(sorted((root / package).rglob("*.py")))
    paths = [p for p in paths if p.is_file()]
    def digest(path):
        content = path.read_bytes().replace(b"\r\n", b"\n")
        # A new proposal or future comparison is deliberately outside today's rules.
        if path.name == "rounds.py":
            tree = ast.parse(content)
            tree.body = [node for node in tree.body if not (isinstance(node, ast.Assign)
                         and any(getattr(t, "id", None) in ("ROUNDS", "NEXT") for t in node.targets))]
            content = ast.dump(tree, include_attributes=False).encode()
        return hashlib.sha256(content).hexdigest()
    files = {p.relative_to(root).as_posix(): digest(p) for p in paths}
    settings = rounds.fingerprint(spec)
    if not settings:
        raise ValueError("No settings fingerprint")
    contract = {k: spec[k] for k in ("live", "challengers", "sessions", "from", "name")}
    contract.update(tests=rounds.TESTS, different=rounds.MIN_DIFFERENT, runner_pct=rounds.RUNNER_PCT,
                    clean_days=rounds.clean_days(spec))
    policy = {k: os.environ.get(k) for k in ("APEX_SUMMIT_FEATURES", "APEX_SUMMIT_COMPARISON",
              "APEX_RULE_TODAY", "APEX_VETO_OFF", "APEX_SUMMIT_FROM", "APEX_SUMMIT_DIR",
              "APEX_PAIR_FROM", "APEX_SUMMIT_LIVE", "APEX_POOL_FILE", "APEX_POOL_ASOF",
              "APEX_PRIOR_LEVELS", "APEX_SHADOW24", "APEX_PREDICT_MODE")}
    info = {"files": files, "settings": settings, "contract": contract, "overrides": _digest(policy)}
    return dict(info, mark=_digest(info))


def capture_open(data, now):
    """Every live start before the close, ahead of any subscription. The first stamp of the day is kept.

    A start after 09:15 is stamped too, so a late morning does not lose the day by itself and a
    restart on changed rules is always seen. A start after the close stamps nothing: opening the
    screen in the evening with mended code must not mark the finished session as changed.
    """
    from apex import config
    if (now.hour, now.minute) >= config.MARKET_CLOSE:
        return
    day = now.date().isoformat()
    spec, dates = window(day)
    if not dates or day != dates[-1]:
        return
    path = folder(data) / "open" / (day + ".json")
    stamp = manifest(spec)
    prior = read(path)
    if path.exists():
        if not prior or prior.get("day") != day:
            raise ValueError("Unreadable initial policy stamp")
        if prior.get("mark") != stamp["mark"]:
            # A relaunch cannot erase an earlier discrepancy.
            write(path, dict(prior, changed_on_restart=True))
        return
    write(path, dict(stamp, day=day, captured=now.isoformat(),
                     late_start=(now.hour, now.minute) >= config.MARKET_OPEN))


def verify_open(data, spec, day, late=False):
    """late: the day is being filled in afterwards. Today's files say nothing about that day,
    so its own launch stamp is the only witness and is taken as recorded."""
    from apex import config
    issues = []
    stamp = read(folder(data) / "open" / (day + ".json"))
    mark = None
    if not stamp or stamp.get("day") != day or not stamp.get("mark"):
        issues.append("Missing launch record of the trading rules")
    elif stamp.get("changed_on_restart"):
        issues.append("Trading rules changed between two starts on this day")
    elif late:
        mark = stamp["mark"]
    else:
        closed = manifest(spec)
        mark = closed["mark"]
        if stamp["mark"] != mark or any(stamp.get(k) != json.loads(json.dumps(v)) for k, v in closed.items()):
            issues.append("Trading rules or settings changed since launch")
    if int(day[:4]) not in config.NSE_COMPLETE_CALENDARS:
        issues.append("Trading calendar coverage is unverified")
    return mark, issues


def rebaselines(data):
    """Days on which the owner knowingly changed the trading rules inside a round: {day: reason}."""
    rec = read(folder(data) / "rebaseline.json").get("days")
    return {d: str(why)[:200] for d, why in rec.items() if isinstance(d, str)} if isinstance(rec, dict) else {}


def rebaseline(data, day, reason):
    """Record that the rules change on DAY is deliberate. Earlier days stay counted, the round goes on,
    and the report names the day. Without this record a changed day is left out of the count."""
    if date.fromisoformat(day).isoformat() != day or not str(reason).strip():
        raise ValueError("Give the first session under the new rules and a reason")
    days = rebaselines(data)
    days[day] = str(reason).strip()[:200]
    write(folder(data) / "rebaseline.json", {"days": dict(sorted(days.items()))})
    return days


def luck_pct(diffs):
    """Share of all ways of flipping the signs of the daily differences that give a lead at least
    this large. It is the chance of this lead if the challenger were no better than the live
    account. None with fewer than five differing days: there is nothing to say yet."""
    values = [abs(x) for x in diffs if x]
    if len(values) < 5 or len(values) > 24:
        return None
    sums = [0.0]
    for v in values:
        sums = [s + v for s in sums] + [s - v for s in sums]
    lead = sum(x for x in diffs if x) - 1e-9
    return round(100.0 * sum(s >= lead for s in sums) / len(sums), 1)


def _sum(rows, key):
    return sum(r.get(key) or 0 for r in rows)


def _risk(rows):
    return dict(depth_trades=_sum(rows, "full_depth_trades"), touch_legs=_sum(rows, "touch_legs"),
                touch_notional_rs=round(_sum(rows, "touch_notional_rs"), 2),
                unpriced_legs=_sum(rows, "unpriced_legs"), runners=_sum(rows, "runners"),
                drawdown_rs=round(max((abs(r.get("max_drawdown_rs") or 0) for r in rows), default=0), 2),
                worst_day_rs=min((r["net_rs"] for r in rows), default=None),
                runner_net_rs=round(_sum(rows, "runner_net_rs"), 2),
                lost_runners=_sum(rows, "lost_runners"), displaced=_sum(rows, "displaced"))


def assess(spec, dates, records):
    """Apply the original six screens on valid matched days. Partial data cannot qualify."""
    live = spec["live"]
    participants = [live, *spec["challengers"]]
    slim = {a: {} for a in participants}
    problems = {a: [] for a in participants}
    drift, baseline, moved = [], None, []
    need = rounds.clean_days(spec)
    for d in dates:
        rec = records.get(d) or {}
        accounts = rec.get("accounts") or {}
        mark = rec.get("mark")
        defects = list(rec.get("issues", []))
        if rec.get("day") != d or not mark:
            defects.append("No verified session record")
        if mark and rec.get("rebaseline") and baseline not in (None, mark):
            baseline = mark
            moved.append(d + " · " + str(rec["rebaseline"]))
        if mark and baseline is None:
            baseline = mark
        if mark and mark != baseline:
            drift.append(d)
            defects.append("Trading rules differ from the round's start")
        if defects:
            problems[live].append(d + " · " + ", ".join(defects))
            continue
        for a in participants:
            item = accounts.get(a) or {}
            if not item.get("valid") or item.get("net_rs") is None or item.get("coverage_issues"):
                why = ", ".join(item.get("reasons") or item.get("coverage_issues") or ["Missing or incomplete journal"])
                problems[a].append(d + " · " + why)
            elif a == live or d in slim[live]:
                slim[a][d] = item

    result = rounds.standing(spec, slim, dates[-1] if dates else spec["from"])
    n, target = len(dates), spec["sessions"]
    if n > target:
        raise ValueError("Overlapping windows")
    complete = n == target
    eligible = len(slim[live])
    result.update(done=n, over=complete, eligible_days=eligible, issues=problems[live],
                  clean_days_needed=need, rebaselined=moved,
                  last_day=dates[-1] if dates else None, scheduled_days=list(dates),
                  rules_changed=drift, mark=baseline,
                  continuation=bool(spec.get("continuation")), passed=[])
    result["live_risk"] = _risk(list(slim[live].values()))
    result["live_runners"] = result["live_risk"]["runners"]
    for row in result["rows"]:
        a = row["account"]
        common = slim[a]
        row.update(_risk(list(common.values())))
        # The same extra cost on both sides. An account that copies the live one shows zero.
        live_touch = _sum([slim[live][d] for d in common], "touch_notional_rs")
        row["stressed_ahead_rs"] = round(row["ahead_rs"] - .0025 * (row["touch_notional_rs"] - live_touch), 2)
        legs = 2 * row["trades"]
        row["estimated_pct"] = round(100.0 * row["touch_legs"] / legs, 1) if legs else None
        missing = eligible - len(common)
        enough = len(common) >= need
        diffs = [round(r["net_rs"] - slim[live][d]["net_rs"], 2) for d, r in common.items()]
        row.update(name=book_names.short(a), missing_days=missing, issues=problems[a], enough_days=enough,
                   luck_pct=luck_pct(diffs),
                   passed=complete and enough and all(row["tests"].values()))
        if row["passed"]:
            result["passed"].append(a)
        row["status"] = ("Awaiting first session" if not n else "Collecting" if not complete else
                         "Too few clean days" if not enough else
                         "Candidate · confirm next round" if row["passed"] else "Did not pass")
        row["matched_live_runners"] = _sum([slim[live][d] for d in common], "runners")
        row["matched_live_trades"] = _sum([slim[live][d] for d in common], "trades")
        row["daily"] = [{"day": d, "live_rs": slim[live][d]["net_rs"], "net_rs": r["net_rs"],
                         "delta_rs": round(r["net_rs"] - slim[live][d]["net_rs"], 2)}
                        for d, r in common.items()]
    # Only complete comparisons can lead. A draw is not a win for the live account.
    viable = [r for r in result["rows"] if r["days"] and (r["enough_days"] or not complete)]
    lead = max(viable, key=lambda x: x["ahead_rs"], default=None)
    ahead = lead and lead["ahead_rs"] > 0
    result.update(leader=lead["account"] if ahead else None,
                  leader_ahead_rs=lead["ahead_rs"] if ahead else None,
                  incomplete=complete and eligible < need,
                  dropped_days=n - eligible,
                  tied=bool(lead and lead["ahead_rs"] == 0))
    return result


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4 and sys.argv[1] == "rebaseline":
        from apex import config
        base = sys.argv[5] if len(sys.argv) > 5 and sys.argv[4] == "--data" else str(config.DATA_DIR)
        for d, why in rebaseline(base, sys.argv[2], sys.argv[3]).items():
            print(d, "·", why)
    else:
        print('usage: py -3.13 -m apex.conductor.evolution_round rebaseline YYYY-MM-DD "reason" [--data DIR]')
