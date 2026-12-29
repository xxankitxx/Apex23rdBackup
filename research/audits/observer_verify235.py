"""Audit generated Doc 235 receipts without starting the worker, application or a replay."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/evidence235"


def read(name):
    return json.loads((DATA / (name + ".json")).read_bytes())


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def source(dest, summary):
    # Old and new suites used the same helper and static files. Reverse the
    # saved worker diff only on an isolated copy. Never apply it to the app.
    worker = Path("apex/session_evidence.cjs")
    (dest / "apex/static").mkdir(parents=True)
    (dest / "tests").mkdir()
    (dest / worker).write_bytes((ROOT/worker).read_bytes().replace(b"\r\n",b"\n"))
    subprocess.run(["git", "apply", "--reverse", str(DATA/"worker.patch")], cwd=dest, check=True)
    (dest / worker).write_bytes((dest/worker).read_bytes().replace(b"\r\n",b"\n").replace(b"\n",b"\r\n"))
    assert digest(dest / worker) == summary["pre_observer_sha256"]
    names = ["insight-"+k for k in ["levels","stocks","flows","model","research","extremes"]]
    names += ["sr-history","sr-paper","sr-level-books","premium-lab","discovery234","execution234","forward234"]
    files = ["apex/static/"+k+".js" for k in names]+["tests/observer187.cjs"]
    for path in files:
        shutil.copyfile(ROOT/path,dest/path)
    return hashlib.sha256(b"".join(k.encode()+b"\0"+(dest/k).read_bytes()
                                   for k in [worker.as_posix()]+files)).hexdigest()


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-copy", type=Path, help="Optional new empty directory for repeating paired tests")
    args = parser.parse_args()
    s = read("summary")
    assert s["generated_only"] is True
    for name, value in s["hashes"].items():
        assert digest(ROOT/name) == value, name
    release = json.loads((ROOT/"docs/evidence234/observer.json").read_bytes())
    old = release["sourceHashes"][1]
    current = read("original")["rows"][0]["sourceHashes"][1]
    with tempfile.TemporaryDirectory() as tmp:
        assert source(Path(tmp),s) == old
        if args.prior_copy:
            args.prior_copy.mkdir(exist_ok=False)
            shutil.copytree(tmp,args.prior_copy,dirs_exist_ok=True)
    checked = 0
    for name, report in s["profiles"].items():
        runs = read(name)
        assert len(runs)==2
        trials = [trial for run in runs for trial in run["trials"]]
        assert all(run["generated_only"] for run in runs)
        groups = {}
        for trial in trials:
            variant = trial["variant"]
            key = str(trial["width"])+(" ladder" if trial["testDay"]=="2026-12-29" else "")
            assert trial["sourceHash"] == (old if variant=="prior" else current)
            assert trial["proof"] == s["proof"][key]
            proof = trial["proof"]
            assert (proof["publications"],proof["checkpoints"],proof["gaps"])==(1201,301,0)
            if "ladder" not in key:
                prior = next(r["proof"] for r in release["rows"] if r["width"]==trial["width"] and "proof" in r)
                for k in ["inputs","accounts"]:
                    assert proof[k]==prior[k]
            assert len(trial["times"])==721
            assert ("--single-threaded" in trial["flags"]) == (name=="single_cpu" and variant=="current")
            groups.setdefault((key,variant),[]).extend(trial["times"])
            checked += 1
        for key,variants in report.items():
            for variant,row in variants.items():
                ms=sorted(groups[key,variant])
                assert len(ms)==row["n"]==2884
                assert row["peak"]==ms[-1] and row["over_200_ms"]==sum(x>=200 for x in ms)
                for p in [50,95,99]:
                    assert row["p"+str(p)] == ms[math.ceil(len(ms)*p/100)-1]
    assert checked==72
    caps=read("exploration")
    assert len(caps)==s["generated_batches_exploratory"]
    for r in caps.values():
        key=str(r["width"])+(" ladder" if r["testDay"]=="2026-12-29" else "")
        assert r["proof"]==s["proof"][key]
    pipe=read("pipe")
    assert len(pipe)==8 and sum(v["seen"] for v in pipe)==440
    for v in pipe:
        assert v["sent"]==v["seen"] and v["gaps"]==0 and v["books"]==8
        assert {"before","signal","fill","sale"} <= set(v["stages"])
    print("Verified prior source, hashes, 72 paired batches including rejected tuning,",
          len(caps),"exploratory batches and 440 paced publications.")


if __name__=="__main__":
    main()
