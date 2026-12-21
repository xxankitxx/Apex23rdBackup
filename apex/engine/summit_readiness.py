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
    from .conductor import AdaptiveConductor
    from .summit_policy import ManagedSummit

    if (champion != "conductor" or tuple(config.SUMMIT_LIVE_BOOKS) != tuple(FEATURES)
            or not config.PAPER_ONLY or not config.FILL_NEXT_PRINT or not config.SUMMIT_ENTRY_ENABLED
            or "summit_turn" not in order or "edge_clock" in order):
        raise ValueError("Check the lead account, paper fills and Summit settings")
    for name, features in FEATURES.items():
        policy = lead if name == champion else parallel.get(name)
        params = config.VARIANTS.get(name, {})
        if (name not in order or not params.get("conductor") or
                (name != champion and params.get("shadow_policy") != "summit")):
            raise ValueError(f"Account registration missing for {name}")
        kind = ManagedSummit if features else AdaptiveConductor
        if (type(policy) is not kind or policy.name != name or policy.policy != "summit"
                or getattr(policy, "features", set()) != features or not policy.members
                or any(m["book"] not in order for m in policy.members)):
            raise ValueError(f"Missing or incorrect Summit policy or source for {name}")


def check_restored(day, loaded, sources=()):
    """Never silently start over or combine an old account with a fresh copy."""
    if loaded is None:
        return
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
                    or (name in FEATURES and p.get("src") not in loaded)):
                raise ValueError(f"Invalid saved position for {name}")
