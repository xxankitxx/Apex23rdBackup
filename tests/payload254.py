"""Create an offline display fixture using the actual JS recorder and Python reviewer."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex.conductor import evolution_learning as review


def fixture(*options):
    return json.loads(subprocess.check_output(
        ["node", str(ROOT / "tests" / "learning254.cjs"), "--json", *options], cwd=ROOT))


def project(base, bundle):
    day = bundle["rows"][0]["day"]
    path = Path(base)/"evidence"/f"evolution-{day}.jsonl"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(b"".join(json.dumps(r).encode()+b"\n" for r in bundle["rows"]))
    a = dict(day=day, mark="fixture", review_version="generated",
             accounts={"conductor":dict(valid=True,trades=len(bundle["lead"]))})
    public = review.close(base, a, bundle["lead"], [a])
    public["generated"] = True  # Visible even when the panel is exported without its test harness.
    return dict(day=day, automation=public), a


if __name__ == "__main__":
    if "--decision257" in sys.argv:
        from tests.test_challenge254 import blocks
        from apex.conductor import challenge254
        case = json.loads(subprocess.check_output(["node",str(Path(__file__).with_name("accounts254.cjs")),"--json"]))
        result = blocks(case,40)[-1]
        public = challenge254.public(result)
        assert public["released"] and public["recommendation"]=="D"
        print(json.dumps(public,allow_nan=False))
    else:
        with tempfile.TemporaryDirectory() as d:
            print(json.dumps(project(d, fixture())[0], allow_nan=False))
