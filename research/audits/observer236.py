"""Generated observer ABBA trials against Doc 235. No market data or engine."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
from observer_pairs235 import ROOT, TRACE, stats, progress

sys.path.insert(0, str(ROOT))
from apex.evidence_recorder import Recorder


def matched(commands):
    """Run the same 24 updates first on one worker, then the other.

    Neither worker sees the other's state. Alternate which goes first, to
    separate slower periods on this machine from actual code differences.
    """
    children = []
    try:
        for cmd in commands:
            children.append(subprocess.Popen(cmd+["--matched"], cwd=ROOT, text=True,
                                             stdin=subprocess.PIPE, stdout=subprocess.PIPE))
        for child in children:
            assert child.stdout.readline().strip()=="ready 0"
        outcomes = {}
        for block,start in enumerate(range(0,1201,24)):
            for i in ([0,1] if block%2==0 else [1,0]):
                child=children[i]
                child.stdin.write("continue\n")
                child.stdin.flush()
                line=child.stdout.readline()
                if start==1200:
                    outcomes[i]=json.loads(line)
                    child.stdin.close()
                    assert not child.wait(timeout=10)
                else:
                    assert line.strip()==f"ready {start+24}",line
        return iter([outcomes[0],outcomes[1]])
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--matched", action="store_true")
    parser.add_argument("--ordinary-only", action="store_true")
    args = parser.parse_args()
    node, reason = Recorder.runtime()
    assert node, reason
    cmd = Recorder.command(node)
    flags = cmd[1:cmd.index(str(Recorder.SCRIPT))]
    original = json.loads((ROOT/"docs/evidence235/ordinary.json").read_bytes())[0]["trials"]
    plan = ["before","after","after","before"] if not args.reverse else ["after","before","before","after"]
    cases = [(8,False)] if args.ordinary_only else [(8,False),(8,True),(150,False)]
    result = dict(generated_only=True, matched=args.matched, trials=[], summaries=[])
    total = len(cases)*len(plan)
    for n, later in cases:
        archived = next(x for x in original if x["variant"]=="current" and x["width"]==n and
                        (x["testDay"]=="2026-12-29")==later)
        groups = {"before":[], "after":[]}
        expected = None
        def command(variant):
            return [
                node,*flags,str(TRACE),str(n),variant,str(ROOT if variant=="after" else args.original),
                "--inspect236","--samples",*(["--later"] if later else []),*(["--trace"] if args.trace else [])]
        for i,variant in enumerate(plan):
            progress(len(result["trials"]),total,f"{n} options, {variant}" + (" with depth" if later else ""))
            if args.matched:
                if i%2==0:
                    batch=matched([command(k) for k in plan[i:i+2]])
                trial=next(batch)
            else:
                trial=json.loads(subprocess.check_output(command(variant),cwd=ROOT))
            assert trial["variant"]==variant
            proof = trial["proof"]
            if variant=="before":
                assert trial["sourceHash"]==archived["sourceHash"]
                assert proof["files"]==archived["proof"]["files"]
            for field in ("inputs","accounts","snapshots","publications","checkpoints","gaps"):
                assert proof[field]==archived["proof"][field],field
            expected = expected or proof["normalizedFiles"]
            assert expected==proof["normalizedFiles"],"journals changed beyond the verified code stamp"
            assert len(trial["times"])==721
            groups[variant].extend(trial["times"])
            result["trials"].append(trial)
        summary = {k:stats(v) for k,v in groups.items()}
        print(n, later, summary, flush=True)
        result["summaries"].append(dict(width=n,later=later,**summary))
    args.results.write_text(json.dumps(result,separators=(",",":"))+"\n",encoding="utf8")
    progress(total,total,"Verified inputs, accounts, snapshots and journal payloads")


if __name__=="__main__":
    main()
