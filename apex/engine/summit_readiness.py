"""Invariants shared by the launcher and the engine. No per-tick work."""
import math

from .. import config


FEATURES = {
    "conductor": {"entry", "plan", "pressure"},
    "trial_summit": set(),
    "trial_plan_pressure": {"plan", "pressure"},
    "trial_entry": {"entry"},
}


# 23 Dec (docs/187): the shape from config.PAIR_FROM. "conductor" is the pair follower; the account it replaced runs
# on as conductor_y23; the three trial accounts are unchanged; three more pair shadows. name -> (kind, features or
# pair policy).
PAIR_ACCOUNTS = {
    "conductor": ("pair", "pair"),
    "conductor_y23": ("summit", {"entry", "plan", "pressure"}),
    "conductor_pf": ("pair", "pf"),
    "conductor_p4": ("pair", "p4"),
    "conductor_pp": ("pair", "pp"),
    "conductor_pl": ("pair", "pl"),
    "trial_summit": ("summit", set()),
    "trial_plan_pressure": ("summit", {"plan", "pressure"}),
    "trial_entry": ("summit", {"entry"}),
}


# 30 Dec (docs/245, docs/246): three more pair accounts, required from config.EVE_FROM.
DEC31_ACCOUNTS = {"conductor_ee": ("pair", "ee"), "conductor_e50": ("pair", "e50"), "conductor_cp": ("pair", "cp")}


def pair_day(day):
    return bool(day) and config.pair_on(day)


def pair_accounts(day):
    """PAIR_ACCOUNTS of a session day."""
    return dict(PAIR_ACCOUNTS, **DEC31_ACCOUNTS) if config.eve_on(day) else PAIR_ACCOUNTS


def account_sources(day):
    """{account: the books it may hold a trade of} for the day's required accounts."""
    from .conductor import PAIR_POLICIES, summit_books
    if not pair_day(day):
        return {name: None for name in FEATURES}
    return {name: (PAIR_POLICIES[what] if kind == "pair" else summit_books(day))
            for name, (kind, what) in pair_accounts(day).items()}


def _check_pair_accounts(champion, order, lead, parallel):
    """The pair's shape, checked as strictly as the four accounts were: a wrong class, a wrong book, a wrong order,
    a rule or a guard on a pair account, or a missing shadow stops the start and says which account."""
    from .conductor import AdaptiveConductor, PairConductor, PAIR_POLICIES, summit_books, tier_of
    from .summit_policy import ManagedSummit

    accounts = pair_accounts(lead.day)
    if (champion != "conductor" or set(config.live_books(lead.day)) != set(accounts)
            or tuple(config.panel_books(lead.day)) != ("conductor",) + tuple(config.PAIR_SHADOWS)
            + tuple(config.dec31_shadows(lead.day))
            or tuple(config.PAIR_BOOKS) != ("apex_edge", "spot_orb45")
            or not config.PAPER_ONLY or not config.FILL_NEXT_PRINT or not config.SUMMIT_ENTRY_ENABLED
            or "summit_turn" not in order or "edge_clock" in order):
        raise ValueError("Check the lead account, paper fills and Summit settings")
    summit_expected = summit_books(lead.day)
    reference = parallel.get("conductor_y23")
    for name, (kind, what) in accounts.items():
        policy = lead if name == champion else parallel.get(name)
        params = config.VARIANTS.get(name, {})
        want_policy = what if kind == "pair" else "summit"
        if (name not in order or not params.get("conductor") or
                (name != champion and params.get("shadow_policy") != want_policy)):
            raise ValueError(f"Account registration missing for {name}")
        if policy is None or policy.name != name or policy.day != lead.day or not policy.members:
            raise ValueError(f"Missing account or account without books: {name}")
        books = tuple(m.get("book") for m in policy.members)
        if any(m["book"] not in order or tier_of(m) != 1 or m.get("rule") is not None for m in policy.members):
            raise ValueError(f"Unknown book, filler or rule on a book of {name}")
        if kind == "pair":
            if (type(policy) is not PairConductor or policy.policy != what or books != tuple(PAIR_POLICIES[what])
                    or policy.guards or getattr(policy, "regime_mode", False) or hasattr(policy, "features")):
                raise ValueError(f"Missing or incorrect pair account {name}: books {books}")
        else:
            cls = ManagedSummit if what else AdaptiveConductor
            if (type(policy) is not cls or policy.policy != "summit" or getattr(policy, "features", set()) != what
                    or books != summit_expected or reference is None
                    or tuple(policy.guards) != tuple(reference.guards)
                    or any(m.get("standing") != ref.get("standing") for m, ref in zip(policy.members, reference.members))):
                raise ValueError(f"Missing or incorrect Summit policy or source for {name}")


def check_accounts(champion, order, lead, parallel):
    from .conductor import AdaptiveConductor, summit_books, tier_of
    from .summit_policy import ManagedSummit

    if pair_day(getattr(lead, "day", None)):
        return _check_pair_accounts(champion, order, lead, parallel)
    if (champion != "conductor" or tuple(config.SUMMIT_LIVE_BOOKS) != tuple(FEATURES)
            or not config.PAPER_ONLY or not config.FILL_NEXT_PRINT or not config.SUMMIT_ENTRY_ENABLED
            or not getattr(lead, "day", None) or "summit_turn" not in order or "edge_clock" in order):
        raise ValueError("Check the lead account, paper fills and Summit settings")
    expected = summit_books(lead.day)
    for name, features in FEATURES.items():
        policy = lead if name == champion else parallel.get(name)
        params = config.VARIANTS.get(name, {})
        if (name not in order or not params.get("conductor") or
                (name != champion and params.get("shadow_policy") != "summit")):
            raise ValueError(f"Account registration missing for {name}")
        kind = ManagedSummit if features else AdaptiveConductor
        if (type(policy) is not kind or policy.name != name or policy.policy != "summit"
                or getattr(policy, "features", set()) != features or not policy.members
                or policy.day != lead.day or tuple(m.get("book") for m in policy.members) != expected
                or tuple(policy.guards) != tuple(lead.guards)
                or any(m.get("standing") != ref.get("standing") for m, ref in zip(policy.members, lead.members))
                or any(m["book"] not in order or tier_of(m) != 1 or m.get("rule") is not None
                       for m in policy.members)):
            raise ValueError(f"Missing or incorrect Summit policy or source for {name}")


def _check_first_start(day):
    """Missing checkpoint is normal until a same-day journal records account activity."""
    import json
    import os
    import re

    activity = ("entry", "exit", "management", "adjustment", "takeover")
    for name in (pair_accounts(day) if pair_day(day) else FEATURES):
        path = os.path.join(config.PAPER_DIR, f"{name}_{day}.jsonl")
        try:
            handle = open(path, encoding="utf-8")
        except FileNotFoundError:
            continue
        with handle:
            for n, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except ValueError as exc:
                    # 24 Dec: a process killed inside a write leaves half a last line. When it can still be read that
                    # the row was no trade ("flat" before the open), it must not keep the engine from starting. The next
                    # start ends that half line with a newline, so it need not be the last one (23 Dec review).
                    said = re.findall(r'"event": "(\w*)', line)      # every one: a trade row may be glued to the cut one
                    if said and not any(a.startswith(e) for e in said for a in activity):
                        continue
                    raise ValueError(f"Cannot verify missing checkpoint against {name} journal line {n}") from exc
                if not isinstance(row, dict):
                    raise ValueError(f"Invalid {name} journal line {n}")
                if row.get("event") in activity:
                    raise ValueError(f"Missing saved accounts for {day} despite {name} {row['event']} at line {n}")


def check_restored(day, loaded, sources=()):
    """Never silently start over or combine an old account with a fresh copy."""
    if loaded is None:
        _check_first_start(day)
        return
    sources = tuple(sources)
    held = account_sources(day)                    # from PAIR_FROM each account has its own books
    if pair_day(day):
        sources = tuple(dict.fromkeys(b for books in held.values() for b in books))
    for name in (*held, "summit_turn", *sources):
        b = loaded.get(name)
        if b is None or b.name != name or b.day != day:
            raise ValueError(f"Missing or mismatched saved account {name} for {day}")
        expected = config.VARIANTS[name]
        if any(b.p.get(k) != expected.get(k) for k in ("conductor", "shadow_policy", "council")):
            raise ValueError(f"Saved account policy changed for {name}")
        if isinstance(b.capital, bool) or not math.isfinite(b.capital):
            raise ValueError(f"Invalid saved capital for {name}")
        if b.pos is not None:
            p = b.pos
            if (not p.get("key") or not math.isfinite(p["entry"]) or p["entry"] <= 0
                    or type(p["lots"]) is not int or p["qty"] <= 0 or p["qty"] != p["lots"] * config.LOT_SIZE
                    or (name in held and (p.get("src") not in loaded
                                          or (sources and p.get("src") not in (held[name] or sources))))):
                raise ValueError(f"Invalid saved position for {name}")
