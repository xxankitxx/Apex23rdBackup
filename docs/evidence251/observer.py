"""Generated matched observer bursts only. Windows, from the working checkout.

Run with py -3.13 -B docs/evidence251/observer.py. No market inputs.
The Doc 241 driver alternates processes on each publication. Only the
opportunity diagnostics are allowed to differ in the saved dashboard state.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research/audits"))
from compare242 import retry_progress
retry_progress()
from paired241 import compare, Recorder, CASES, progress, make_script, stats

BASE = "19acc0ff"
CASES_251 = ("flat", "held", "ten", "wide")


def main(dest, traced):
    node, reason = Recorder.runtime()
    assert node, reason
    cmd = Recorder.command(node)
    flags = cmd[1:cmd.index(str(Recorder.SCRIPT))]
    names = ["apex/session_evidence.cjs", "tests/observer187.cjs"]
    names.extend("apex/static/"+n+".js" for n in
                 ("insight-levels", "insight-stocks", "insight-flows", "insight-model", "insight-research",
                  "insight-extremes", "sr-history", "sr-paper", "sr-level-books", "premium-lab",
                  "discovery234", "execution234", "forward234"))
    for name in names:
        path = dest/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.check_output(["git", "show", BASE+":"+name], cwd=ROOT))
    results = {"baseline": BASE, "generated_only": True, "instrumented": traced, "cases": {}}
    n = 0
    total = len(CASES_251)*2402
    output = Path(__file__).with_name("phases.json" if traced else "observer.json")
    for case in CASES_251:
        width, later, held = CASES[case]
        script = dest/(case+".cjs")
        make_script(script, traced, held)
        source = script.read_text(encoding="utf-8")
        old = "snaps.update(fs.readFileSync(observer.snap));"
        assert source.count(old) == source.count("gate && i%24===0") == 1
        source = source.replace("gate && i%24===0", "gate").replace(
            old, "const {opportunity,...rest}=snap;snaps.update(JSON.stringify(rest));")
        script.write_text(source, encoding="utf-8")
        def command(tag):
            return [node, *flags, str(script), str(width), tag, str(ROOT if tag == "after" else dest),
                    "--inspect236", "--samples", "--matched", *(["--later"] if later else []),
                    *(["--trace"] if traced else [])]
        times = {"before": [], "after": []}
        runs = []
        for order in (("before", "after"), ("after", "before")):
            trials, host = compare([command(tag) for tag in order], case+" "+"/".join(order), n, total)
            n += 1201
            a, b = trials
            assert a["tradeCheck"] == b["tradeCheck"]
            for field in ("inputs", "accounts", "snapshots", "publications", "checkpoints", "gaps"):
                assert a["proof"][field] == b["proof"][field], (case, field)
            assert a["proof"]["gaps"] == 0
            for tag, row in zip(order, trials, strict=True):
                assert row["variant"] == tag and len(row["times"]) == 721
                times[tag].extend(row["times"])
                runs.append({k: row[k] for k in ("variant", "sourceHash", "proof", "tradeCheck",
                                                   "timed", "peakRSSMiB", "cycles", "cpuMs")})
                if traced:
                    runs[-1].update(peak=row["slowest"][0], forward=row["phase"]["forward"],
                                    control=stats(row["control"]["us"]),
                                    perf_pct=stats([m["perf_pct"] for m in host if m.get("perf_pct")] or [0]))
        results["cases"][case] = dict(runs=runs, **{tag: stats(values) for tag, values in times.items()})
        print(case, results["cases"][case]["before"], results["cases"][case]["after"], flush=True)
        output.write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")
    progress(total, total, "Generated observer pairs checked")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with tempfile.TemporaryDirectory(prefix="doc251-") as d:
        main(Path(d), "--trace" in sys.argv)
