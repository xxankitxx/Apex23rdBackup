"""Invariants shared by the launcher and the engine. No per-tick work."""
import math

from .. import config


FEATURES = {
    "conductor": {"entry", "plan", "pressure"},
    "trial_summit": set(),
    "trial_plan_pressure": {"plan", "pressure"},
    "trial_entry": {"entry"},
}


def check_accounts(champion, order, lead, parallel):
    from .conductor import AdaptiveConductor, account_books, tier_of
    from .summit_policy import ManagedSummit

    if (champion != "conductor" or tuple(config.SUMMIT_LIVE_BOOKS) != tuple(FEATURES)
            or not config.PAPER_ONLY or not config.FILL_NEXT_PRINT or not config.SUMMIT_ENTRY_ENABLED
            or not getattr(lead, "day", None) or "summit_turn" not in order or "edge_clock" in order):
        raise ValueError("Check the lead account, paper fills and Summit settings")
    expected = account_books(lead.day)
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

    for name in FEATURES:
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
                    raise ValueError(f"Cannot verify missing checkpoint against {name} journal line {n}") from exc
                if not isinstance(row, dict):
                    raise ValueError(f"Invalid {name} journal line {n}")
                if row.get("event") in ("entry", "exit", "management", "adjustment", "takeover"):
                    raise ValueError(f"Missing saved accounts for {day} despite {name} {row['event']} at line {n}")


def check_restored(day, loaded, sources=()):
    """Never silently start over or combine an old account with a fresh copy."""
    if loaded is None:
        _check_first_start(day)
        return
    sources = tuple(sources)
    for name in (*FEATURES, "summit_turn", *sources):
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
                    or (name in FEATURES and (p.get("src") not in loaded
                                             or (sources and p.get("src") not in sources)))):
                raise ValueError(f"Invalid saved position for {name}")
