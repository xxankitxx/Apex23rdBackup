"""Check Doc 229 from the two original *closed* observer and account archives.
No market tape, hypothetical order, strategy evaluation, data publication or server.
An empty destination outside the checkout may be used for inspecting the five reports.
"""
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex import gateway
from apex.conductor import evolution, evolution_round as cycle
import run_apex

DAYS = {"2026-12-24": (18631.08, 5659, 4132), "2026-12-28": (13870.18, 12263, 10617)}


def digest(path):
    with path.open("rb") as f:
        return sha256(f.read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT/"data")
    ap.add_argument("--export", type=Path)
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    data = args.data.resolve()
    if args.export and (args.export.exists() or args.export.resolve().is_relative_to(ROOT)
                        or args.export.resolve().is_relative_to(data)):
        raise SystemExit("Use a new output directory outside the source and checkout")
    required = {data/"forecast_lab"/"record_summary.json"}
    for day in DAYS:
        required.update([data/"paper"/(day+".json"), data/"logs"/("perf_"+day+".jsonl"),
                         data/"evidence"/(day+".jsonl"), data/"paper"/("events_"+day+".jsonl"),
                         data/"paper"/("conductor_"+day+".jsonl")])
    required.update((data/"shadow24"/max(DAYS)).glob("*/*.json*"))
    if not any(p.name=="decisions.jsonl" for p in required):
        raise SystemExit("FAIL missing the original Shadow 24 decisions")
    for p in sorted(required):
        if not p.is_file() or not p.stat().st_size:
            raise SystemExit("FAIL missing original "+p.name)
    with TemporaryDirectory(prefix="apex-doc229-") as td:
        target = Path(td)
        paths = set(required)
        for day in DAYS:
            paths.update((data/"paper").glob("*"+day+".jsonl"))
            paths.update((data/"evidence").glob("sr-paper-"+day+".jsonl"))
        inputs = {p:digest(p) for p in sorted(paths)}
        print(len(inputs),"original files. Input manifest",cycle._digest({p.relative_to(data).as_posix():x for p,x in inputs.items()}))
        for p in paths:
            dest = target/p.relative_to(data)
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(p,dest)
        run_apex.live_policy_defaults(os.environ)
        gateway.config.DATA_DIR = str(target)
        base = cycle.folder(target)
        assert target.resolve() != data and base.is_relative_to(target)
        for day,(net, five, fifteen) in DAYS.items():
            before = perf_counter()
            output = io.StringIO()
            with redirect_stdout(output):
                run_apex.scorecard_after_close(str(target), day=day)
            elapsed = perf_counter()-before
            assert "Progress review published for "+day in output.getvalue(), output.getvalue()
            report = cycle.read(base/"reviews"/(day+".json"))
            review = json.loads(gateway.evolution().body)
            record = evolution._summary(base,day)
            assert record["review_version"] == evolution._review_version() == report["review_version"]
            assert report["sealed_session"]["digest"] == cycle._digest(record)
            assert review["live"]["net_rs"] == gateway.record_summary()["last"]["net_rs"] == net
            assert review["day"]==day and review["round"]["done"]==0 and len(review["scores"])==7
            assert not review["round"]["passed"] and record["live"]["trades"]==4
            evidence = report["evidence"]
            horizons = evidence["observations"]["horizons"]
            assert [horizons[h]["matched"] for h in ("5m","15m")]==[five,fifteen]
            print(day, f"{elapsed:.2f}s", "net",net,"review",record["review_version"],"published bytes",len(gateway.evolution().body))
            print("health",record["health"],"guard", {k:v for k,v in evidence["guard"].items() if k!="intervals"})
            print("funnel",evidence["funnel"])
            for h,obj in horizons.items():
                print(h,{k:obj[k] for k in ("matched","size_changed","across_break","spaced","move_bounds_pct","missing")})
            if day==max(DAYS):
                assert len(review["shadow"])==24 and review["cases"][1]["kind"]=="Loss"
                checks = report["details"]["shadow_checks"]
                assert checks["distinct"]==340 and checks["rows"]==420
                print("checks",checks)
        assert inputs=={p:digest(p) for p in inputs}
        for p in sorted(base.rglob("*.json")):
            print(p.relative_to(base).as_posix(),digest(p))
        if args.export:
            shutil.copytree(base,args.export)
    assert not target.exists()
    print("PASS archived ledger, launcher child, HTTP payload, missing-data guards, sources unchanged, temporary folder cleared")


if __name__=="__main__":
    main()
