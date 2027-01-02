"""Forward-only, non-overlapping comparisons. No signals, orders, or changes to routing.

The launcher takes a version stamp before subscriptions. Everything else runs in the
after-close scorecard process. An incomplete session uses its scheduled slot and
cannot be removed to obtain a better result.
"""
from bisect import bisect_left
from datetime import date, timedelta
import ast
import hashlib
import json
import os
from pathlib import Path
from statistics import median

from apex import book_names, fsutil
from . import rounds


# Comparison safeguards, deliberately separate from prices, orders and the
# six registered screens. A change requires fresh confirmation evidence.
def review_policy():
    return dict(version=3, adjusted_gate_pct=5, minimum_lead_rs=10,
                worst_mad_fraction=.10, worst_floor_rs=10, worst_cap_rs=1000,
                stress_bps=[25, 100, 300], stress_gate_bps=25,
                depth_different_needed=rounds.MIN_DIFFERENT,
                require_positive_depth_if_estimated=True)


def review_policy_id():
    return _digest(review_policy())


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
    An interrupted comparison stays incomplete. Its cut-off is declared in the
    register, never inferred from profits, missing data or changed fingerprints.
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
            cutoff = spec.get("interrupted_after")
            if cutoff and seen and len(seen) < spec["sessions"] and spec["from"] <= cutoff < d:
                # Consume this marker exactly once. No change of account set,
                # window length or tests. Never take a proposal mid-round.
                number += 1
                spec.pop("interrupted_after")
                spec.update({"from": d, "name": f"Round {number}", "fresh_after": cutoff,
                             "registration_from": used})
                seen = []
            elif len(seen) == spec["sessions"]:
                number += 1
                # A successor dated on a holiday or inside a running round starts at the next
                # boundary. It never cuts a round short and never stops the nightly count.
                candidate = next((r for r in reversed(sources) if used < r["from"] <= d), None)
                if candidate:
                    used = candidate["from"]
                    spec = dict(candidate, **{"from": d})
                else:
                    spec.pop("interrupted_after", None)
                    spec.pop("fresh_after", None)
                    spec.pop("registration_from", None)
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
    if spec["from"] <= spec.get("interrupted_after", "") <= day and seen:
        return [f"{spec['name']} was interrupted after {spec['interrupted_after']}. "
                "The same accounts start a separate full comparison on the next session."]
    first = min(r["from"] for r in register)
    registered = spec.get("registration_from", spec["from"])
    later = sorted(r["from"] for r in register if r["from"] > registered)
    if not later:
        return []
    cursor, left = max(date.fromisoformat(day), date.fromisoformat(first)-timedelta(days=1)), spec["sessions"] - len(seen) + 1
    for _ in range(800):
        cursor += timedelta(days=1)
        left -= int(bool(session(cursor)))
        if not left:
            break
    else:
        return []
    boundary = cursor.isoformat()
    due = [r for r in register if registered < r["from"] <= boundary]
    if not due:
        name = next(r.get("name", "The next round") for r in register if r["from"] == later[0])
        return [f"{name} is dated {later[0]}, after the next start on {boundary}. The same challengers run again first."]
    chosen = sorted(due, key=lambda r: r["from"])[-1]
    notes = []
    if len(due) > 1:
        notes.append(f"Multiple candidates for the {boundary} boundary. Only {chosen['name']} will start.")
    if chosen["from"] != boundary:
        notes.append(f"{chosen['name']} is dated {chosen['from']}. It will start on {boundary}, the first session after this round.")
    return notes


def _policy_id(info):
    # A fresh window has a different date and name. Those labels cannot certify or
    # invalidate a repeat, while changed rules, participants or data overrides can.
    contract = {k: v for k, v in info["contract"].items() if k not in ("from", "name")}
    return _digest(dict(files=info["files"], settings=info["settings"],
                        contract=contract, overrides=info["overrides"]))


def _overrides(env=None):
    env = os.environ if env is None else env
    policy = {k: env.get(k) for k in ("APEX_SUMMIT_FEATURES", "APEX_SUMMIT_COMPARISON",
              "APEX_RULE_TODAY", "APEX_VETO_OFF", "APEX_SUMMIT_FROM", "APEX_SUMMIT_DIR",
              "APEX_PAIR_FROM", "APEX_SUMMIT_LIVE", "APEX_POOL_FILE", "APEX_POOL_ASOF",
              "APEX_PRIOR_LEVELS", "APEX_SHADOW24", "APEX_PREDICT_MODE")}
    return _digest(policy)


def _session_inputs(day):
    """The daily model can roll as designed. A swap within one session is different."""
    from apex import config
    from apex.predict import registry
    chosen = (config.PREDICT_MODEL if config.PREDICT_MODE == "discovery"
              else registry.pick(day)[0] if config.PREDICT_MODE == "chronological" else None)
    digest = lambda p: hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return {"forecast": digest(chosen) if chosen else None, "ranges": digest(config.PREDICT_RANGES)}


def _sources(root, env=None):
    """Collect file identity in one directory traversal. Windows supplies size and time in scandir."""
    paths = [root / p for p in ("apex/config.py", "apex/engine_main.py", "apex/greeks.py",
             "apex/conductor/rounds.py", "apex/rules/register.json", "apex/rules/pool.json",
             "apex/quant/params.json", "apex/predict/reenter_v1.json")]
    files = {p.relative_to(root).as_posix(): p for p in paths}
    env = os.environ if env is None else env
    if env.get("APEX_POOL_FILE"):
        pool = Path(env["APEX_POOL_FILE"])
        files["override_pool"] = pool if pool.is_absolute() else root / pool
    meta = {}
    for key, p in files.items():
        try:
            s = p.stat()
            meta[key] = [s.st_size, s.st_mtime_ns]
        except FileNotFoundError:
            meta[key] = None
    stack = ["apex/engine", "apex/quant", "apex/predict"]
    while stack:
        package = stack.pop()
        try:
            stream = os.scandir(root / package)
        except FileNotFoundError:
            continue
        with stream:
            for item in stream:
                if item.name == "__pycache__":
                    continue
                key = package + "/" + item.name
                if item.is_dir(follow_symlinks=False):
                    stack.append(key)
                elif item.name.endswith(".py") and item.is_file():
                    s = item.stat()
                    files[key] = Path(item.path)
                    meta[key] = [s.st_size, s.st_mtime_ns]
    return files, meta


def _contract(spec):
    contract = {k: spec[k] for k in ("live", "challengers", "sessions", "from", "name")}
    contract.update(tests=rounds.TESTS, different=rounds.MIN_DIFFERENT, runner_pct=rounds.RUNNER_PCT,
                    clean_days=rounds.clean_days(spec))
    return contract


def manifest(spec, root=None, *, sources=None, stats=None, env=None, raw=False, witnessed=None):
    """Hash the code and settings that decide a trade. Dynamic quotes stay out.

    The review, the scorecard, the launcher and the screen are deliberately left out: mending
    how a result is counted or shown must not throw away the sessions already counted. Line
    endings are ignored, so a git checkout that rewrites them does not look like a rule change.
    """
    root = Path(root or Path(__file__).resolve().parents[2])
    if sources is None or stats is None:
        sources, stats = _sources(root, env)
    def digest(name, path):
        content = path.read_bytes().replace(b"\r\n", b"\n")
        # A launcher reads bytes once before subscriptions. AST conversion
        # runs exclusively after close, on exactly those witnessed bytes.
        if raw or witnessed is not None:
            source_hash = hashlib.sha256(content).hexdigest()
            if raw:
                return source_hash
            if witnessed.get(name) != source_hash:
                raise ValueError("Source changed after launch")
        # A new proposal or future comparison is deliberately outside today's rules.
        # The AST drops comments, layout and line numbers. Preserve strings,
        # docstrings, nested statements and literal values, even in config.py.
        if name.endswith(".py"):
            tree = ast.parse(content, filename=name)
            if name == "apex/conductor/rounds.py":
                tree.body = [node for node in tree.body if not (isinstance(node, ast.Assign)
                             and any(getattr(t, "id", None) in ("ROUNDS", "NEXT") for t in node.targets))]
            content = ast.dump(tree, include_attributes=False).encode()
        return hashlib.sha256(content).hexdigest()
    files = {name: digest(name, p) if stats[name] else "missing" for name, p in sources.items()}
    if witnessed is not None and (files.keys() != witnessed.keys()
            or any((v == "missing") != (witnessed[k] == "missing") for k,v in files.items())):
        raise ValueError("Source list changed after launch")
    settings = rounds.fingerprint(spec)
    if not settings:
        raise ValueError("No settings fingerprint")
    info = {"files": files, "settings": settings, "contract": _contract(spec), "overrides": _overrides(env)}
    return dict(info, mark=_policy_id(info))


def capture_open(data, now, *, engine_env=None, inherited=None):
    """Every live start before the close. Freeze the last verified pre-open build.

    A start after 09:15 is stamped too, so a late morning does not lose the day by itself and a
    restart checks settings and source metadata. A start after the close stamps nothing: opening the
    screen in the evening with mended code must not mark the finished session as changed.
    """
    from apex import config
    day = now.date().isoformat()
    spec, dates = window(day)
    # The supervisor may stay up overnight even after a holiday/evening
    # launch. Keep that build in memory only, never write a launch for it.
    record = (now.hour, now.minute) < config.MARKET_CLOSE and dates and day == dates[-1]
    if not record and engine_env is None:
        return
    path = folder(data) / "open" / (day + ".json")
    prior = read(path) if record else {}
    sources, stats = _sources(Path(__file__).resolve().parents[2], engine_env)
    inputs = _session_inputs(day)
    # An ordinary same-session restart compares inexpensive filesystem metadata
    # and the effective settings. Full content hashes are checked at shutdown.
    if (inherited is None and prior.get("day") == day and prior.get("source_stats") == stats
            and prior.get("session_inputs") == inputs and prior.get("overrides") == _overrides(engine_env)
            and prior.get("review_policy_id") == review_policy_id()
            and prior.get("settings") == rounds.fingerprint(spec)
            and prior.get("contract") == json.loads(json.dumps(_contract(spec)))):
        return _digest([prior["mark"], inputs]) if prior.get("mark") and not prior.get("changed_on_restart") else None
    stamp = dict(manifest(spec, sources=sources, stats=stats, env=engine_env, raw=True),
                 session_inputs=inputs, review_policy_id=review_policy_id(), witness="bytes-v1")
    identity = _digest([stamp["mark"], inputs])
    if inherited is not None and inherited != identity:
        raise ValueError("Cannot attest a different build or model on an overnight engine")
    if not record:
        return identity
    if path.exists():
        if not prior or prior.get("day") != day:
            raise ValueError("Unreadable initial policy stamp")
        if prior.get("changed_on_restart"):
            return
        if prior.get("digest") != _digest({k:v for k,v in prior.items() if k != "digest"}):
            raise ValueError("Damaged initial policy stamp")
        if (prior.get("mark") == stamp["mark"] and prior.get("session_inputs") == inputs
                and prior.get("review_policy_id") == stamp["review_policy_id"]):
            return identity
        # Before opening no exchange minute has run. Keep the superseded
        # witness. A revised, pre-registered comparison cannot be substituted.
        if ((now.hour, now.minute) < config.MARKET_OPEN and prior.get("late_start") is False
                and prior.get("contract") == json.loads(json.dumps(stamp["contract"]))
                and prior.get("review_policy_id") == stamp["review_policy_id"]
                and not (folder(data) / "days" / (day + ".json")).exists()):
            stamp["pre_open_history"] = [*prior.get("pre_open_history", []),
                                        {k: prior[k] for k in ("captured","digest","mark","session_inputs")}]
        else:
            write(path, dict(prior, changed_on_restart=True))
            return
    stamp.update(day=day, captured=now.isoformat(), late_start=(now.hour, now.minute) >= config.MARKET_OPEN,
                 source_stats=stats)
    write(path, dict(stamp, digest=_digest(stamp)))
    return identity


def verify_open(data, spec, day, late=False):
    """For a late close keep that day's settings and actual launch inputs.
    Only canonicalise source whose byte digest matches the saved witness."""
    from apex import config
    issues = []
    stamp = read(folder(data) / "open" / (day + ".json"))
    mark = None
    if not stamp or stamp.get("day") != day or not stamp.get("mark"):
        issues.append("Missing launch record of the trading rules")
    elif stamp.get("changed_on_restart"):
        issues.append("Trading rules changed between two starts on this day")
    elif (stamp.pop("digest", None) != _digest(stamp) or stamp["mark"] != _policy_id(stamp)
          or any(stamp["contract"].get(k) != spec.get(k) for k in ("from","name","sessions","live","challengers"))):
        issues.append("Damaged or incompatible launch record")
    elif stamp.get("review_policy_id") != review_policy_id():
        issues.append("Review safeguards at launch cannot be matched")
    elif stamp.get("witness") != "bytes-v1":
        issues.append("Unknown source witness at launch")
    else:
        try:
            closed = manifest(spec, witnessed=stamp["files"])
        except (OSError, ValueError, SyntaxError):
            issues.append("Trading source cannot be matched to its launch record")
        else:
            if not late and (_session_inputs(day) != stamp["session_inputs"] or
                    any(stamp.get(k) != json.loads(json.dumps(closed[k])) for k in ("contract", "overrides", "settings"))):
                issues.append("Trading rules or settings changed since launch")
            else:
                mark = _policy_id(dict(stamp, files=closed["files"]))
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


def _sign_flip_pct(diffs):
    """Exact one-sided reference under independent, sign-symmetric paired daily differences.

    Enumerate the two halves independently in integer paise. Even at 24 differences
    only 2 x 4096 sums are needed. This is not a probability that an edge is real.
    """
    cents = [round(x * 100) for x in diffs]
    values = [abs(x) for x in cents if x]
    if len(values) < 5 or len(values) > 24:
        return None
    def sums(group):
        result = [0]
        for v in group:
            result = [s + v for s in result] + [s - v for s in result]
        return result
    half = len(values)//2
    left, right = sums(values[:half]), sorted(sums(values[half:]))
    lead = sum(cents)
    count = sum(len(right) - bisect_left(right, lead - x) for x in left)
    return 100 * count / (len(left) * len(right))


def luck_pct(diffs):
    """Display rounding for the original field. Use the unrounded reference for comparisons."""
    pct = _sign_flip_pct(diffs)
    return round(pct, 1) if pct is not None else None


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


def _loss_tolerance(matched, policy):
    """A bounded materiality rule on matched live days only. No fitting to a contender."""
    if not matched:
        return None
    values = [r["net_rs"] for r in matched]
    center = median(values)
    mad = median(abs(value - center) for value in values)
    return round(min(policy["worst_cap_rs"],
                     max(policy["worst_floor_rs"], policy["worst_mad_fraction"] * mad)), 2)


def _estimated(row):
    # Never give an undocumented, traded day depth credit. No-trade dates
    # remain matched ties and cannot by themselves prove an executable edge.
    trades = row.get("trades", 0)
    return bool(row.get("estimated") or row.get("touch_legs") or row.get("unpriced_legs")
                or trades and (row.get("touch_legs") is None or row.get("full_depth_trades") != trades))


def _account_issue(item):
    if not item.get("valid") or item.get("net_rs") is None or item.get("coverage_issues"):
        return ", ".join(item.get("reasons") or item.get("coverage_issues") or ["Missing or incomplete journal"])
    return None


def assess(spec, dates, records):
    """Apply the original six screens on valid matched days. Partial data cannot qualify."""
    live = spec["live"]
    participants = [live, *spec["challengers"]]
    slim = {a: {} for a in participants}
    problems = {a: [] for a in participants}
    drift, baseline, moved = [], None, []
    need = rounds.clean_days(spec)
    policy = review_policy()
    policy_key = _digest(policy)
    for d in dates:
        rec = records.get(d) or {}
        accounts = rec.get("accounts") or {}
        mark = rec.get("mark")
        defects = list(rec.get("issues", []))
        if rec.get("day") != d or not mark:
            defects.append("No verified session record")
        if rec.get("review_policy_id", policy_key) != policy_key:
            defects.append("Review safeguards differ from those sealed for this session")
        # A defective opening/close earns no authority over the rest of the round.
        if defects:
            problems[live].append(d + " · " + ", ".join(defects))
            continue
        # A verified rule mark still reveals later drift, even if that day's
        # lead is unusable. It cannot set or move the baseline on its own.
        problem = _account_issue(accounts.get(live) or {})
        if problem is not None:
            defects.append(problem)
        elif rec.get("rebaseline") and baseline not in (None, mark):
            baseline = mark
            moved.append(d + " · " + str(rec["rebaseline"]))
        elif baseline is None:
            baseline = mark
        if baseline is not None and mark != baseline:
            drift.append(d)
            defects.append("Trading rules differ from the round's start")
        if defects:
            problems[live].append(d + " · " + ", ".join(defects))
            continue
        slim[live][d] = accounts[live]
        for a in spec["challengers"]:
            item = accounts.get(a) or {}
            why = _account_issue(item)
            if why is not None:
                problems[a].append(d + " · " + why)
            else:
                slim[a][d] = item

    result = rounds.standing(spec, slim, dates[-1] if dates else spec["from"])
    n, target = len(dates), spec["sessions"]
    if n > target:
        raise ValueError("Overlapping windows")
    complete = n == target
    eligible = len(slim[live])
    result.update(done=n, over=complete, eligible_days=eligible, issues=problems[live],
                  review_policy=policy, review_policy_id=policy_key,
                  clean_days_needed=need, rebaselined=moved,
                  last_day=dates[-1] if dates else None, scheduled_days=list(dates), eligible_dates=list(slim[live]),
                  rules_changed=drift, mark=baseline, policy_id=baseline if not moved else None,
                  continuation=bool(spec.get("continuation")), passed=[])
    if spec.get("fresh_after"):
        result["fresh_after"] = spec["fresh_after"]
    result["live_risk"] = _risk(list(slim[live].values()))
    result["live_runners"] = result["live_risk"]["runners"]
    for row in result["rows"]:
        a = row["account"]
        common = slim[a]
        row.update(_risk(list(common.values())))
        # The same extra cost on both sides. An account that copies the live one shows zero.
        matched = [slim[live][d] for d in common]
        live_touch = _sum(matched, "touch_notional_rs")
        gap = row["touch_notional_rs"] - live_touch
        row["stress_table"] = [dict(bps=bps, ahead_rs=round(row["ahead_rs"] - bps * gap / 10000, 2))
                               for bps in policy["stress_bps"]]
        row["stressed_ahead_rs"] = round(row["ahead_rs"] - policy["stress_gate_bps"] * gap / 10000, 2)
        legs = 2 * row["trades"]
        row["estimated_pct"] = round(100.0 * row["touch_legs"] / legs, 1) if legs else None
        live_legs = 2 * _sum(matched, "trades")
        row["matched_live_estimated_pct"] = round(100 * _sum(matched, "touch_legs") / live_legs, 1) if live_legs else None
        missing = eligible - len(common)
        enough = len(common) >= need
        diffs = [round(r["net_rs"] - slim[live][d]["net_rs"], 2) for d, r in common.items()]
        exact = _sign_flip_pct(diffs)
        adjusted = min(100, exact * len(result["rows"])) if exact is not None else None
        worst = min((r["net_rs"] for r in matched), default=None)
        tolerance = _loss_tolerance(matched, policy)
        excess = round(max(0, min(0, worst)-row["worst_day_rs"]), 2) if matched else None
        priced = [v for d,v in zip(common, diffs)
                  if not _estimated(common[d]) and not _estimated(slim[live][d])]
        different_priced = sum(v != 0 for v in priced)
        row.update(matched_live_worst_rs=worst,
                   worst_tolerance_rs=tolerance, worst_excess_rs=excess,
                   execution_unverified=len(priced) < len(common),
                   depth_days=len(priced), depth_different=different_priced,
                   depth_ahead_rs=round(sum(priced), 2) if priced else None,
                   adjusted_pct=round(adjusted, 6) if adjusted is not None else None,
                   sign_flip_pct=round(exact, 6) if exact is not None else None)
        row.update(name=book_names.short(a), missing_days=missing, issues=problems[a], enough_days=enough,
                   luck_pct=round(exact, 1) if exact is not None else None,
                   passed=complete and enough and all(row["tests"].values()))
        # These are diagnostic objections to a second-round confirmation, not
        # new trading rules or retrospective changes to the registered six screens.
        warnings = row["guard_notes"] = []
        if row["passed"]:
            result["passed"].append(a)
            if adjusted is None or adjusted > policy["adjusted_gate_pct"]:
                warnings.append("Weak paired evidence after allowing for every challenger in this round.")
            if row["ahead_rs"] < policy["minimum_lead_rs"] * (row["better"] + row["worse"]):
                warnings.append("Average lead below one basis point of the ₹100,000 reset per differing day.")
            if excess > tolerance:
                warnings.append(f"Worst matched loss exceeded the live account's by ₹{excess:,.2f} "
                                f"(tolerance ₹{tolerance:,.2f}).")
            if row["stressed_ahead_rs"] <= 0:
                warnings.append("The lead disappears under equal price stress.")
            if policy["require_positive_depth_if_estimated"] and row["execution_unverified"]:
                if not priced:
                    warnings.append("No matched day without estimated fills. Execution cannot be confirmed.")
                elif row["depth_ahead_rs"] <= 0:
                    warnings.append("The lead disappears on days without estimated fills.")
                elif different_priced < policy["depth_different_needed"]:
                    warnings.append(f'Only {different_priced} differing days without estimated fills. '
                                    f'Confirmation needs {policy["depth_different_needed"]}.')
                elif row["depth_ahead_rs"] < policy["minimum_lead_rs"] * different_priced:
                    warnings.append(f'Average lead below ₹{policy["minimum_lead_rs"]} per differing day '
                                    'without estimated fills. Execution cannot be confirmed.')
            if moved:
                warnings.append("Multiple versions were combined under an owner re-baseline.")
        row["status"] = ("Awaiting first session" if not n else "Collecting" if not complete else
                         "Too few clean days" if not enough else
                         "Too few different days" if not row["tests"]["days"] else
                         "Candidate · review concerns" if warnings else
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
