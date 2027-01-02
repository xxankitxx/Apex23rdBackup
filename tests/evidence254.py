"""Write a reproducible audit example from generated events only, never market data."""
import json
import sys
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
tools = run_path(str(HERE/"payload254.py"))
from apex.conductor import challenge254, evolution_learning

def node(name, *args):
    return json.loads(subprocess.check_output(["node",str(HERE/name),*args],cwd=ROOT))


if __name__ == "__main__":
    pack = node("accounts254.cjs", "--json")
    params = run_path(str(HERE/"test_challenge254.py"))["sample"](pack)
    review = challenge254.evaluate(**params)
    assert review["comparable"] and not review["released"] and not review["recommendation"]
    receipt = {"scope":"Generated events only. No market observation, recommendation or performance claim.",
               "method":evolution_learning.method_id(),
               "accountTests":node("accounts254.cjs"),"learnerTests":node("learning254.cjs"),
               "accountExample":review["today"], "probes":[]}
    for opt in ([],["--lead"]):
        generated = tools["fixture"](*opt)
        with tempfile.TemporaryDirectory() as folder:
            view, day = tools["project"](folder,generated)
            detail = day["automation254"]
            assert detail["clean"] and not detail["accounts"]["today"]["faults"]
            receipt["probes"].append(dict(rows=len(generated["rows"]), coverage=detail["coverage"],
                publications=generated["rows"][-1]["publications"],officialCount=len(generated["lead"]),
                cases=detail["observations"],branches=detail["branches"]))
    target = ROOT/"docs"/("evidence257" if "--doc257" in sys.argv else "evidence254")/"generated-ledgers.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(receipt,allow_nan=False,indent=2)+"\n",encoding="utf-8")
    print(target.name,sha256(target.read_bytes()).hexdigest())
    for name, book in review["today"]["values"].items():
        print(name,book["net"],book["fees"],book["trades"],book["lost"],book.get("changes",{}).get("A0",{}))
