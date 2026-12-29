"""Offline generated S/R checks from the production observer through the journal reader."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from apex.conductor.evolution_sr import compare
from apex.evidence_recorder import Recorder


@pytest.mark.skipif(not shutil.which("node"), reason="needs the observer Node runtime")
def test_observer_pair_to_report(tmp_path, monkeypatch):
    monkeypatch.delenv("APEX_SR_PAPER_ON", raising=False)
    config = Recorder.observer_env("test")["APEX_SR_PAPER"]
    assert json.loads(config)["start"] == 100000
    run = subprocess.run(
        ["node", "-e", """
          const f=require('./tests/sr_pair_fixture230.cjs');
          const receipt=f.generate(process.argv[1],JSON.parse(process.argv[2]));
          process.stdout.write(JSON.stringify(receipt));
        """, str(tmp_path), config],
        cwd=Path(__file__).resolve().parents[1], check=True, capture_output=True,
        encoding="utf-8", timeout=30,
    )
    receipt = json.loads(run.stdout)
    result = compare(tmp_path, receipt["day"])
    assert not result["eligible"] and any("break" in msg for msg in result["issues"])
    assert result["booked_delta_rs"] == 39054.86
    for name, gross, charges in (("raw", -14560, 245.78), ("weighted", 24570, 320.92)):
        book = result["books"][name]
        assert book["observed_sold_rs"] == round(gross - charges, 2)
        assert book["observed_sold_rs"] == round(receipt[name]["cash"] - 100000, 2)
        assert book["fees_rs"] == charges
        assert book["gross_rs"] == gross
        assert book["fills"] == 1
        assert book["closes"] == 1
        assert book["observer"]["rankReadings"] == 15
        assert book["trades"][0]["qty"] == 14 * 65
        assert book["trades"][0]["trigger"] < book["trades"][0]["t_in"]
    assert result["books"]["weighted"]["trades"][0]["points"] == 6.75
    assert result["books"]["raw"]["trades"][0]["points"] == 2.85


def test_explicit_opt_out_has_no_experiment(monkeypatch):
    monkeypatch.setenv("APEX_SR_PAPER_ON", "0")
    assert "APEX_SR_PAPER" not in Recorder.observer_env("test")
