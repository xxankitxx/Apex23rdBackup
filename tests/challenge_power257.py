"""Exact synthetic qualification audit. No price feed, engine, tapes or live IO.

Run from the repository root with py -3.13 -B tests/challenge_power257.py
Add --write to save docs/evidence257/challenge-power.json.
"""
import argparse
from collections import Counter
import hashlib
import json
from math import comb
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex.conductor import challenge254 as gate


def distribution(depth, touch, win_pct, persistence):
    """Integer probability masses for the number of positive changes on each type.

    First sign uses the stationary up probability. For later observations, keep
    the previous sign with probability persistence/100, else redraw afresh.
    """
    states = {(None, 0, 0): 1}
    for at in range(depth + touch):
        following = Counter()
        for (previous, d, t), mass in states.items():
            up = win_pct * 100 if previous is None else (
                win_pct * (100 - persistence) + 100 * persistence * previous)
            following[1, d + int(at < depth), t + int(at >= depth)] += mass * up
            following[0, d, t] += mass * (10000 - up)
        states = following
    result = Counter()
    for (_, d, t), mass in states.items():
        result[d, t] += mass
    assert sum(result.values()) == 10000 ** (depth + touch)
    return result


def summary_day(delta, estimated):
    # Invented post-cost P&L and turnover inputs to the statistical gates,
    # not market fills, fee calculations, or actual order/account receipts.
    # First trade loses 5000. A second makes 11000 on a differing day, or
    # 4000 on a shared losing day. Each day has one touch and one sweep.
    def position(identity, amount, touch):
        return dict(key=identity, t_in=identity, qty=975, fill_entry=90,
                    fill_exit=90 + (amount + 200) / 975, fees_rs=200,
                    net_rs=amount, origin="pair", exclusion=None,
                    fill_in="touch" if touch else "sweep", fill_out="sweep")

    def positions(change):
        return [position(1, -5000, not estimated),
                position(2, (11000 if delta else 4000) + change, estimated)]

    baseline, trial = positions(0), positions(delta)
    reference = dict(gate._summary(baseline), estimated=1)
    evidence = gate._evidence(baseline, {gate._ident(t): t for t in baseline},
                              trial, [], {}, "A")
    harm = gate._harm(baseline, trial)
    challenger = dict(gate._summary(trial), evidence={"A": evidence, "A0": evidence},
                      harm={"A": harm, "A0": harm})
    return dict(A=reference, A0=reference, B=challenger)


def qualified(depth, touch):
    """The gate depends only on the two win counts for this fixed scenario.

    The cash reference and mirror are identical. We still exercise both
    branches. Daily cash resets and order-invariant statistics permit exact
    enumeration of count pairs in lieu of replaying all permutations.
    """
    if 1 + depth + touch < gate.rounds.MIN_CLEAN:
        return set()
    anchor = summary_day(0, False)
    positive, negative = [summary_day(v, False) for v in (2000, -2000)]
    est_plus, est_minus = [summary_day(v, True) for v in (2000, -2000)]
    passes = set()
    for d in range(depth + 1):
        for t in range(touch + 1):
            days = ([anchor] + [positive]*d + [negative]*(depth-d) +
                    [est_plus]*t + [est_minus]*(touch-t))
            reasons = [gate._totals(days, "B", ref)[1] for ref in ("A", "A0")]
            assert reasons[0] == reasons[1]
            if not any(reasons):
                passes.add((d, t))
    return passes


def rates(depth, touch):
    passes = qualified(depth, touch)
    scenarios = []
    for win, rho in ((50, 0), (70, 0), (90, 0), (50, 65)):
        masses = distribution(depth, touch, win, rho)
        p = sum(masses[pair] for pair in passes) / sum(masses.values())
        if not rho:
            independent = sum(comb(depth, d)*comb(touch, t)*(win/100)**(d+t)*
                              (1-win/100)**(depth+touch-d-t) for d, t in passes)
            assert abs(p-independent) < 1e-12
        # The best passing challenger in discovery has the same future
        # probability as any other in this homogeneous, fresh-block model.
        nominate = 1 - (1 - p)**len(gate.TESTS)
        scenarios.append(dict(winPct=win, persistencePct=rho, expectedDiffRs=40*win-2000,
                              oneCandidateOneBlock=round(p, 12),
                              anyOfThreeNomination=round(nominate, 12),
                              frozenNomineeConfirmed=round(nominate*p, 12),
                              exactlyCorrelatedCandidatesConfirmed=round(p*p, 12)))
    # Unweighted paths are equiprobable only in the independent fair null.
    return dict(matchedDays=depth+touch+1, depthChanges=depth, touchChanges=touch,
                fairNullPassingPaths=sum(comb(depth,d)*comb(touch,t) for d,t in passes),
                possibleSignPaths=2**(depth+touch), cases=scenarios)


def report():
    return dict(
        command="py -3.13 -B tests/challenge_power257.py --write",
        policySHA256=hashlib.sha256((ROOT / "docs/evidence257/account-policy.md")
                                    .read_text(encoding="utf-8").encode()).hexdigest(),
        settings=dict(scheduled=gate.BLOCK, minMatching=gate.rounds.MIN_CLEAN,
                      minDifferent=gate.rounds.MIN_DIFFERENT, runnerTotalPct=gate.MIN_RUNNER_TOTAL,
                      runnerEachPct=gate.MIN_RUNNER_EACH, gate=gate.cycle.review_policy()),
        interpretation=[
            "Exact conditional probabilities, 0 to 1. No simulated price paths or real market history.",
            "Identical references. One fixed losing day, then full-depth changes, then touch changes.",
            "Every date has one full-depth and one estimated trade. Each change is +/- INR 2000 net.",
            "Guards on losses, runners, drawdown and costs hold by construction. No new losses, no runners.",
            "Each candidate has equal probability p. Three independent candidates nominate with 1-(1-p)^3.",
            "Only one can confirm in the next independent block. If candidates coincide exactly, use p^2.",
            "Persistence means repeat the last sign with this probability, otherwise draw independently.",
            "A persistent fair null violates sign independence. Adjusted p-values do not protect against it.",
            "Exact enumeration has no sampling error. Unknown market dependence, fills, runner and loss",
            "tradeoffs, and cross-block correlations can materially change these rates. No forecast of profit."],
        cases=[rates(d, t) for d, t in ((19, 0), (14, 5), (11, 4), (7, 12), (10, 3))])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = json.dumps(report(), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        (ROOT / "docs/evidence257/challenge-power.json").write_text(
            result, encoding="utf-8", newline="\n")
    else:
        print(result, end="")
