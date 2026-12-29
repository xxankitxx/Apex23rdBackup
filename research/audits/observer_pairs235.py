"""Compare generated observer bursts, never tapes. One fresh child at a time per lane.

For deliberately constrained scheduling run --lane 0 and --lane 1 concurrently
with the same --cpu. The two lanes run the paired batches in opposite orders.
Affinity applies to new benchmark children only. Each uses temporary disk.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
TRACE = ROOT / "research/audits/observer_trace235.cjs"


def stats(values):
    ordered = sorted(values)
    return dict(n=len(ordered), p50=ordered[math.ceil(len(ordered)*.50)-1],
                p95=ordered[math.ceil(len(ordered)*.95)-1], p99=ordered[math.ceil(len(ordered)*.99)-1],
                peak=ordered[-1], over_200_ms=sum(v >= 200 for v in ordered))


def progress(n, total, stage):
    filename = os.environ.get("CODEX_ACTIVITY_FILE")
    if filename:
        path = Path(filename)
        tmp = path.with_suffix(".progress-tmp")
        tmp.write_text(json.dumps(dict(stage=stage, completed=n, total=total)), encoding="utf-8")
        tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prior", type=Path, help="Unmodified Doc 234 source directory")
    parser.add_argument("output", type=Path, help="Separate results file")
    parser.add_argument("--cpu", type=int, help="Constrain only this test to one logical CPU")
    parser.add_argument("--lane", type=int, choices=[0, 1], default=0)
    parser.add_argument("--trace", action="store_true", help="Enable phase and GC instrumentation")
    parser.add_argument("--ladder", action="store_true", help="Additional recent guards and depth workload")
    args = parser.parse_args()
    if args.cpu is not None:
        import psutil
        psutil.Process().cpu_affinity([args.cpu])
        assert psutil.Process().cpu_affinity() == [args.cpu]
    sys.path.insert(0, str(ROOT))
    from apex.evidence_recorder import Recorder
    node, reason = Recorder.runtime()
    assert node, reason
    launch = Recorder.command(node)
    options = launch[1:launch.index(str(Recorder.SCRIPT))]
    schedule = [(8, False), (150, False)] + ([(8, True)] if args.ladder else [])
    program = ("prior", "current", "current", "prior")
    if args.lane:
        program = tuple("prior" if v == "current" else "current" for v in program)
    total = len(program)*len(schedule)
    data = dict(generated_only=True, affinity=args.cpu, lane=args.lane, trace=args.trace,
                trials=[], summaries=[])
    for width, later in schedule:
        proof = None
        groups = {"prior": [], "current": []}
        for variant in program:
            stage = f"{variant}, {width} options" + (" with 5 levels" if later else "")
            progress(len(data["trials"]), total, stage)
            cmd = [node, *(options if variant == "current" else ["--max-old-space-size=96"])]
            cmd.extend([str(TRACE), str(width), variant, str(args.prior if variant == "prior" else ROOT), "--samples"])
            if later:
                cmd.append("--later")
            if args.trace:
                cmd.append("--trace")
            start = time.time()
            trial = json.loads(subprocess.check_output(cmd, cwd=ROOT))
            trial.update(start=start, end=time.time())
            assert trial["variant"] == variant
            assert trial["proof"]["gaps"] == 0
            assert trial["proof"]["publications"] == 1201 and trial["proof"]["checkpoints"] == 301
            proof = proof or trial["proof"]
            assert proof == trial["proof"], "input, account, snapshot or journal mismatch"
            assert len(trial["times"]) == 721
            groups[variant].extend(trial["times"])
            data["trials"].append(trial)
        result = {v: stats(times) for v, times in groups.items()}
        data["summaries"].append(dict(width=width, later=later, **result))
        print(width, later, result, flush=True)
    args.output.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf-8")
    progress(total, total, "Checked every batch and output digest")


if __name__ == "__main__":
    main()
