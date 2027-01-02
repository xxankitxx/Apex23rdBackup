"""Generated Doc 256 protection cases and adversarial evidence checks only."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess

import pytest

from apex.conductor import challenge254 as audit


@pytest.fixture(scope="module")
def cases():
    script = Path(__file__).with_name("protect257.cjs")
    return json.loads(subprocess.check_output(["node", str(script), "--json"]))


def validate(bundle):
    x = bundle["x"]
    signal = bundle["rows"][0]
    gap = [(signal["at"]+2, signal["at"]+3)] if x["gaps"] else []
    pair = {(signal["key"], signal["sourceAt"]): {"allow": True}}
    return audit._audit("B", [row for row in bundle["rows"] if row["book"] == "B"], x,
                        bundle["settings"], [], pair, protected=True, interruptions=gap)


@pytest.mark.parametrize("case,net", [
    ("runner",28671.60), ("reversal",-3441.61), ("flat",450.91),
    ("onePoint",4343.42), ("breadth",6289.67), ("volatility",11155.31),
    ("thin",12153.39), ("stale",-3441.61), ("jump",-5387.86),
    ("unavailable",450.91), ("interrupted",-3441.61), ("fast",4343.42),
    ("put",-3441.61)
])
def test_actual_generated_sales(cases, case, net):
    summary, trades, _ = validate(cases[case])
    assert summary["net"] == net and trades[0]["qty"] == 975
    assert cases[case]["sell"]["quoteAt"] > cases[case]["trigger"]["at"]


@pytest.mark.parametrize("case,key,bad", [
    ("flat","leg","retrace"), ("flat","move",2), ("flat","noise",0),
    ("flat","prevAt",0), ("flat","interval.prior",1), ("flat","interval.from",0),
    ("flat","pressure",False), ("flat","now",[]), ("flat","prev",None),
    ("flat","interval.toMark.fee",0), ("flat","peakMark.depthAt",1),
    ("stale","extreme.price",0), ("stale","current.stamp",0),
    ("stale","base.price",25055), ("stale","best",19), ("stale","retrace",0),
    ("stale","leg","premium"), ("breadth","now.stocks",0),
    ("put","current.price",25005),
    ("jump","mark.price",96.1), ("jump","floor",9999),
])
def test_invalid_exit_witnesses(cases,case,key,bad):
    bundle = deepcopy(cases[case])
    proof = next(r["evidence"] for r in bundle["rows"]
                 if r["book"]=="B" and r["kind"]=="account_trigger")
    path = key.split(".")
    for field in path[:-1]:
        proof = proof[field]
    proof[path[-1]] = bad
    with pytest.raises(ValueError):
        validate(bundle)
