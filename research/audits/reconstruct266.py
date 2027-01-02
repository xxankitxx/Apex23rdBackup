"""Reconstruct the shared-process p99 from saved, generated pressure trials only."""
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

if __package__:
    from .tails265 import names
else:
    from tails265 import names


DOCS = Path(__file__).resolve().parents[2] / "docs"
SIDES = ("before", "after")
PYTHON_GROUPS = ("concurrent", "swap", "sustained")
STAGES = ("parse", "files", "calc", "sample", "row", "snapshot")
PHASES = ("pre", "entry", "held", "sale", "post")


def read_pairs(folder):
    """Follow pressure259.cjs warm-up and first-mover rules independently."""
    for name in names:
        data = json.loads((folder / (name + ".json")).read_bytes())
        for trial, run in enumerate(data["runs"], 1):
            hz = run["hz"]
            assert len(run["rows"]) == run["accepted"] == 232 * hz
            for i, row in enumerate(run["rows"]):
                first = ((i + (i // hz if hz % 2 == 0 else 0)) & 1) ^ run["reverse"]
                assert i == row["i"] and row["first"] == SIDES[first]
                if i < 10 * hz:
                    continue
                for side in SIDES:
                    clock = row[side]
                    assert 0 <= clock["gc"] <= clock["elapsed"] and math.isfinite(clock["elapsed"])
                phase = ("pre" if i < 40 * hz else "entry" if i == 40 * hz else
                         "held" if i < 130 * hz else "sale" if i == 130 * hz else "post")
                yield dict(name=name, trial=trial, spec=run["spec"], width=run["width"],
                           hz=hz, phase=phase, **row)


def rank(n):
    # ceil(0.99 * n), one-based, with no rounding or interpolation.
    return n - n // 100


def cutoff(rows, side):
    return sorted(rows, key=lambda r: r[side]["elapsed"])[rank(len(rows)) - 1]


def crossings(rows, threshold):
    before = after = both = 0
    for row in rows:
        b = row["before"]["elapsed"] > threshold
        a = row["after"]["elapsed"] > threshold
        before += b
        after += a
        both += b and a
    return dict(before=before, after=after, both=both, beforeOnly=before - both,
                afterOnly=after - both, delta=after - before)


def summary(rows, threshold):
    b, a = (cutoff(rows, side)[side]["elapsed"] for side in SIDES)
    return dict(n=len(rows), before=b, after=a, delta=round(a - b, 4),
                over=crossings(rows, threshold), over100=crossings(rows, 100))


def breakdown(rows, threshold):
    result = dict(ms=threshold, **crossings(rows, threshold))
    for side in SIDES:
        tail = [r for r in rows if r[side]["elapsed"] > threshold]
        first = sum(r["first"] == side for r in tail)
        gc = sum(r[side]["gc"] > 0 for r in tail)
        largest = Counter(max(STAGES, key=lambda k: r[side][k] or 0) for r in tail)
        result[side + "Detail"] = dict(
            equal=sum(r[side]["elapsed"] == threshold for r in rows),
            first=first, second=len(tail) - first, gcOverlap=gc, noGcOverlap=len(tail) - gc,
            largestStage=dict(largest), phase=dict(Counter(r["phase"] for r in tail)),
            group=dict(Counter(r["name"] for r in tail)),
            width=dict(Counter(str(r["width"]) for r in tail)),
            hz=dict(Counter(str(r["hz"]) for r in tail)))
    return result


def paired_stages(rows):
    # Subclocks can lie inside a larger interval. Keep paired denominators
    # explicit and omit unmeasured stages in both arms instead of imputing time.
    out = {}
    for key in ("elapsed", *STAGES, "scores", "books", "serialize", "write", "swap", "gc"):
        diff = [r["after"][key] - r["before"][key] for r in rows
                if r["before"][key] is not None and r["after"][key] is not None]
        if diff:
            out[key] = dict(n=len(diff), meanDelta=round(statistics.fmean(diff), 4),
                            medianDelta=round(statistics.median(diff), 4))
    return out


def report(folder):
    rows = list(read_pairs(Path(folder)))
    trials = {(r["name"], r["trial"]) for r in rows}
    assert (len(rows), len(trials)) == (14652, 38)
    cutoffs = {side: cutoff(rows, side) for side in SIDES}
    b, a = (cutoffs[s][s]["elapsed"] for s in SIDES)
    loaded = [r for r in rows if r["name"] in PYTHON_GROUPS]
    rest = [r for r in rows if r["name"] not in PYTHON_GROUPS]
    assert len(loaded) == 1776
    groups = {name: summary([r for r in rows if r["name"] == name], b) for name in names}
    phases = {p: summary([r for r in rows if r["phase"] == p], b) for p in PHASES}
    overall = summary(rows, b)
    for parts in (groups, phases):
        for key, value in overall["over"].items():
            assert sum(part["over"][key] for part in parts.values()) == value
    return dict(
        rule="Each warm callback counts once per build. before and after in summaries are p99 ms. "
             "over is strictly above the full pool's exact before p99, even in subsets.",
        rankAscending=rank(len(rows)), rankDescending=len(rows) - rank(len(rows)) + 1,
        trials=len(trials), all=overall, cutoffs=cutoffs,
        thresholds={key: breakdown(rows, ms) for key, ms in (
            ("controlP99", b), ("revisionP99", a), ("doc265ControlP99", 67.6778),
            ("70ms", 70), ("100ms", 100)) if key != "doc265ControlP99" or b != ms},
        groups=groups, phases=phases,
        pythonGroupNames=list(PYTHON_GROUPS), pythonGroups=summary(loaded, b),
        withoutPythonGroups=summary(rest, b),
        order={s + "First": summary([r for r in rows if r["first"] == s], b) for s in SIDES},
        pairedStagesRule="After minus before in ms on jointly measured pairs. "
                         "Subclocks and GC overlap other intervals. Deltas do not decompose p99.",
        pairedStages=dict(all=paired_stages(rows), pythonGroups=paired_stages(loaded),
                          pythonNeitherGc=paired_stages([r for r in loaded
                                                        if all(r[s]["gc"] == 0 for s in SIDES)])))


def main(save=False):
    result = report(DOCS / "evidence265")
    pooled = result["all"]
    assert (pooled["before"], pooled["after"]) == (67.6778, 71.2746)
    assert (pooled["over"]["before"], pooled["over"]["after"], pooled["over"]["both"]) == (146, 189, 26)
    assert result["pythonGroups"]["over"]["delta"] == 41
    path = DOCS / "evidence266" / "old-p99.json"
    if save:
        path.write_bytes((json.dumps(result, indent=1) + "\n").encode())
    else:
        assert json.loads(path.read_bytes()) == result
    print("Doc 265 shared warm callbacks", pooled)


if __name__ == "__main__":
    main("--save" in sys.argv)
