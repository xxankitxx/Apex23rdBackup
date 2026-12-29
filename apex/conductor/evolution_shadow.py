"""After-close Shadow 24 evidence. Never import research or the running comparison.

Freeze the reviewed plan separately from the source of recorded outcomes. A change
must be explicitly recognized before a new profile can count. The parity test
compares this roster to the live register without loading the research package.
"""
from collections import Counter, defaultdict
from types import MappingProxyType


PROFILES = MappingProxyType({
    "conductor_alt": "failed_thrust",
    "conductor_f2": "failed_thrust",
    "conductor_f6": "failed_thrust",
    "conductor_f8": "failed_thrust",
    "conductor_fd": "failed_thrust",
    "conductor_fo": "unconfirmed_recovery",
    "conductor_four": "trend_conflict",
    "conductor_g3": "failed_thrust",
    "conductor_m": "failed_thrust",
    "conductor_p4": "failed_thrust",
    "conductor_rg": "trend_conflict",
    "conductor_rt": "failed_thrust",
    "conductor_sl": "trend_conflict",
    "conductor_ts": "failed_thrust",
    "conductor_wp60": "failed_thrust",
    "conductor_xs": "failed_thrust",
    "fade60": "unconfirmed_recovery",
    "n01_absorb": "failed_thrust",
    "n01_ctl_flow": "trend_conflict",
    "n06_ctl_breadth": "unconfirmed_recovery",
    "p02_clock": "unconfirmed_recovery",
    "p05_adaptive": "unconfirmed_recovery",
    "spot_dc12_t12_1130": "unconfirmed_recovery",
    "spot_dc12_t12_first": "failed_thrust",
})


def decisions(rows, books, low):
    """Roll up recorded actions by book and entry state. Do not infer a decision from a later fill."""
    groups = {name: {} for name in PROFILES}
    seen = set()
    for row in rows:
        name, source, key, trigger = (row[k] for k in ("book", "source", "key", "trigger"))
        identity = source, key, trigger
        if (name not in PROFILES or row["rule"] != PROFILES[name] or not isinstance(source, str)
                or not source or not isinstance(key, str) or not key or type(trigger) not in (int, float)
                or not low <= trigger < low+86400 or row["decision"] not in ("allow", "unknown", "veto")
                or (name, identity) in seen):
            raise ValueError("Bad or duplicate decision")
        regime = row.get("regime") or "Unreported"
        if not isinstance(regime, str) or len(regime) > 50:
            raise ValueError("Bad market state")
        groups[name][identity] = regime, row["decision"]
        seen.add((name, identity))
    for name, actions in groups.items():
        totals = Counter(action for _, action in actions.values())
        if any(totals[k] != books[name].get(k) for k in ("unknown", "veto")):
            raise ValueError("Decision counts do not reconcile")
    return groups


def ledger(side):
    """Full economic identities, equal cash alone is insufficient. No lossy hash or sort across null sources."""
    fields = ("t_out", "entry", "exit", "qty", "fill_entry", "fill_exit", "fill_in", "fill_out",
              "net_rs", "fees_rs", "buy_fee", "capital_after")
    return frozenset((key, tuple(t.get(k) for k in fields)) for key, t in side.items())


def distinct_checks(groups):
    """A shared trigger across accounts is not an independent rule check."""
    outcomes = defaultdict(set)
    for name, actions in groups.items():
        for signal, (_, decision) in actions.items():
            outcomes[signal, PROFILES[name]].add(decision)
    return dict(rows=sum(map(len, groups.values())), distinct=len(outcomes),
                triggers=len({signal for signal, _ in outcomes}),
                mixed=sum(len(values) > 1 for values in outcomes.values()))


def attribution(native, trial, delta):
    """Signed accounting identity on shared entries, using the original gross move for size.

    (q1−q0)*move0 + q1*(move1−move0) − (fees1−fees0) gives the matched net change.
    Execution and timing may differ. Absence alone does not prove a rule veto.
    """
    removed, added, shared = native.keys()-trial.keys(), trial.keys()-native.keys(), native.keys() & trial.keys()
    excluded = round(-sum(native[k]["net_rs"] for k in removed), 2)
    included = round(sum(trial[k]["net_rs"] for k in added), 2)
    size = round(sum((trial[k]["qty"]-native[k]["qty"])*(native[k]["fill_exit"]-native[k]["fill_entry"])
                     for k in shared), 2)
    fees = round(sum(native[k]["fees_rs"]-trial[k]["fees_rs"] for k in shared), 2)
    timing = round(sum(trial[k]["qty"] * ((trial[k]["fill_exit"] - trial[k]["fill_entry"]) -
                                           (native[k]["fill_exit"] - native[k]["fill_entry"]))
                       for k in shared), 2)
    residual = round(delta - excluded - included - size - fees - timing, 2) or 0.
    # Each stored fee and net can be rounded separately. Large differences
    # cannot legitimately be attributed to execution.
    if abs(residual) > .02 * (1 + len(shared)):
        raise ValueError("Unexplained shadow delta")
    return dict(omitted_rs=excluded, added_rs=included, sizing_rs=size, shared_fees_rs=fees,
                execution_timing_rs=timing, rounding_rs=residual, ledger=(ledger(native), ledger(trial)))


def states(name, actions, originals, native, trial=None, links=None):
    """Compare an exact veto with the original hold and the funded variant.

    Re-entry during the original holding interval is a descriptive delay.
    A later trade outside that interval is never matched merely by proximity.
    """
    trial = trial or {}
    links = [] if links is None else links
    by_state = defaultdict(Counter)
    vetoes = {}
    for signal, (state, action) in actions.items():
        by_state[state][action] += 1
        if action == "veto":
            src, contract, trigger = signal
            vetoes[signal] = dict(source=src, contract=contract, trigger=trigger, regime=state,
                                  outcome="no matched original")
    for t in originals:
        key = t.get("src"), t.get("key"), t.get("t_in")
        if key not in native:
            continue
        matched = vetoes.get((key[0] or name, key[1], t.get("trigger_t")))
        if matched is None:
            continue
        if "original_rs" in matched:
            raise ValueError("Ambiguous native trigger")
        group = by_state[matched["regime"]]
        result = native[key]["net_rs"]
        matched.update(original_rs=result, original_in=key[2])
        if key in trial:
            matched.update(outcome="unchanged entry", revised_rs=trial[key]["net_rs"])
            group["unchanged"] += 1
            continue
        # Records without a complete interval cannot show that a veto avoided a trade.
        end = native[key].get("t_out")
        if end is None:
            matched.update(outcome="missing interval")
            continue
        fills = sorted((k for k in trial if k[:2] == key[:2] and key[2] < k[2] <= end),
                       key=lambda k: k[2])
        if fills:
            first = fills[0]
            matched.update(outcome="delayed", revised_rs=trial[first]["net_rs"], revised_in=first[2],
                           reentries=len(fills), delay_s=round(first[2]-matched["trigger"], 3),
                           fill_shift_s=round(first[2]-key[2], 3))
            group["delayed"] += 1
            continue
        matched["outcome"] = "no re-entry during hold"
        group["blocked_won" if result > 0 else "blocked_lost" if result < 0 else "blocked_flat"] += 1
        group["blocked_native_net_rs"] += result
    links.extend(vetoes.values())
    out = {}
    for state, counts in sorted(by_state.items()):
        out[state] = {k: counts[k] for k in ("allow", "unknown", "veto", "delayed", "unchanged",
                                             "blocked_won", "blocked_lost", "blocked_flat")}
        out[state]["blocked_native_net_rs"] = round(counts["blocked_native_net_rs"], 2)
        if counts["blocked_won"] + counts["blocked_lost"] + counts["blocked_flat"] > counts["veto"]:
            raise ValueError("Ambiguous native trigger")
    return out


def state_note(states):
    summary = []
    for name, row in states.items():
        if row["veto"] or row["unknown"]:
            linked = row["blocked_won"] + row["blocked_lost"] + row["blocked_flat"]
            text = f'{name.lower()} · {row["veto"]} vetoes, {row["unknown"]} unknown'
            if row["delayed"]:
                text += f' · {row["delayed"]} delayed'
            if linked:
                text += f' ({linked} without re-entry during hold · original ₹{row["blocked_native_net_rs"]:+,.2f})'
            summary.append(text)
    return (" Decisions by state · " + " / ".join(summary) + ".") if summary else ""
