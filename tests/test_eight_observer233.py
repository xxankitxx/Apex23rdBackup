"""Real Node process and gateway command with generated public inputs, never an exchange or tape."""

import json
import os
import shutil
import subprocess
from datetime import datetime

import pytest

from apex import config
from apex.evidence_recorder import Recorder

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node required")
DAY = "2026-12-30"
BASE = int(datetime.fromisoformat(DAY + "T09:26:00+05:30").timestamp())
BOOKS = dict(srPaper="sr-paper-", srPaperWeighted="sr-paper-weighted-",
             srLevel="sr-level-", srAgree="sr-agree-", srTrap="sr-trap-",
             labExpansion="premium-expansion-", labContinuation="premium-continuation-",
             labProtection="premium-protection-")


def test_observer_only_has_bounded_young_space():
    command = Recorder.command("node")
    assert command[1:command.index(str(Recorder.SCRIPT))] == [
        "--max-old-space-size=96", "--max-semi-space-size=16"]
    assert "NODE_OPTIONS" not in Recorder.child_env()
    assert Recorder.SNAPSHOT_EVERY_S == 1 and Recorder.POLL_S == .20


def test_single_cpu_probe_is_rechecked_and_optional(monkeypatch):
    monkeypatch.setattr(Recorder, "_single_cpu_node", None)
    monkeypatch.setattr(shutil, "which", lambda name: "test-node")
    answers = iter(["v24.22.1 1", "v24.22.1 16", "v24.22.1 1", None, "v22.0.0"])

    def probe(cmd, **kwargs):
        answer = next(answers)
        if answer is None:
            raise subprocess.CalledProcessError(9, cmd)
        if answer == "v22.0.0":
            assert cmd[-1] == "--version"
        return answer

    monkeypatch.setattr(subprocess, "check_output", probe)
    for expected in [True, False, True, False]:
        node, _ = Recorder.runtime()
        assert node == "test-node"
        assert ("--single-threaded" in Recorder.command(node)) is expected
        assert "--max-semi-space-size=16" in Recorder.command(node)
        assert "--single-threaded" not in Recorder.command("other-node")


def publication(sequence, offset, ended=False):
    t = BASE + offset
    s = dict(mode="live", now=datetime.fromtimestamp(t, config.IST).strftime("%Y-%m-%d %H:%M:%S"),
             published_s=t, atm=25000, w0="2027-01-05", reconnects=0, health=dict(lag_s=.1),
             feed="DONE" if ended else "LIVE", phase="CLOSED" if ended else "CTS",
             blackout=dict(on=False, gaps_today=0), heroes=[], trades=[], champion="conductor",
             conductor=dict(policy="pair", features=[]), pos=None, lot_size=65, slice_limit=1755,
             spot=25000, spot_range=dict(age=.1), fut_ltp=25010, fut_age=.1,
             fut_trade_stamp_s=t-.1, fut_trade_age_s=.1)
    return f"{sequence}\t{json.dumps(s)}\n".encode()


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "STATIC_DIR", str(tmp_path/"static"))
    monkeypatch.setattr(config, "PORT", 8780)
    monkeypatch.delenv("APEX_SR_PAPER_ON", raising=False)
    folder = Recorder.directory()
    folder.mkdir()
    Recorder.public_dir().mkdir(parents=True)
    node, _ = Recorder.runtime()
    assert node
    clock = tmp_path/"clock.cjs"
    # A deterministic wall clock allows several real process starts within the
    # worker's 3-second freshness limit, irrespective of host load.
    clock.write_text(f"Date.now = () => {(BASE+2)*1000};", encoding="ascii")

    def start(tag, *rows, ready=8):
        cmd = Recorder.command(node)
        cmd[1:1] = ["--require", str(clock)]
        env = Recorder.observer_env(tag)
        assert json.loads(env["APEX_SR_PAPER"])["start"] == config.START_CAPITAL
        r = subprocess.run(cmd, input=b"".join(rows), capture_output=True, timeout=20, env=env,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=True)
        assert b"uncaught" not in r.stderr and b"failure " not in r.stderr, r.stderr
        assert r.stderr.count(f"paper accounts {ready}/8 verified".encode()) == 1
        raw = (folder/"current.json").read_bytes()
        assert len(raw) <= 1_500_000
        assert raw.endswith(f',"worker":"{tag}"}}'.encode())
        result = json.loads(raw)
        assert result["gatewayBuild"] == env["APEX_GATEWAY_BUILD_ID"]
        return result
    return start, folder


def read(folder, prefix):
    return [json.loads(row) for row in (folder/(prefix+DAY+".jsonl")).read_bytes().splitlines()]


def test_all_eight_start_restart_and_terminal_restart(run):
    start, folder = run
    a = start("1001", publication(2, 0), publication(4, .5), publication(6, 1))
    assert a["srObserver"]["publications"] == 3
    assert a["premium"]["seen"] == 3
    assert a["analysis"]["counts"]["n"] == 2
    for k, prefix in BOOKS.items():
        assert a[k]["day"] == DAY and a[k]["at"] == a["at"] and not a[k].get("disabled")
        assert a[k]["cash"] == a[k]["start"] == config.START_CAPITAL
        opening, = read(folder, prefix)
        assert opening["observer"]["publications"] == 1
        assert opening["events"] == []
    end = start("1002", publication(8, 1.5), publication(10, 1.8, True))
    assert end["health"]["starts"] == 2 and end["health"]["failures"] == 0
    assert end["srObserver"]["publications"] == 5
    assert end["srObserver"]["publicationGaps"] == end["srObserver"]["rejected"] == 0
    assert end["analysis"]["counts"]["n"] == 2
    for k, prefix in BOOKS.items():
        assert end[k]["ended"] and not end[k].get("disabled")
        assert end[k]["at"] == end["at"]
        _, closing = read(folder, prefix)
        assert closing["observer"] == end["srObserver"]
        assert closing["events"] == [{"kind": "end", "at": end["at"]}]
    after = start("1003", publication(12, 2, True))
    assert after["premium"]["ended"] and after["premium"]["at"] == after["at"]
    assert after["premium"]["closedAt"] == end["at"]
    assert len(read(folder, "")) == 2
    for k, prefix in BOOKS.items():
        assert after[k]["ended"] and after[k]["at"] == after["at"]
        assert len(read(folder, prefix)) == 2
    assert sum(x["kind"] == "end" for x in read(folder, "premium-decisions-")) == 1


@pytest.mark.parametrize("key,fault", [("srAgree","missing"), ("srPaper","newline"),
                                        ("labContinuation","torn")])
def test_one_failed_journal_isolated(run, key, fault):
    start, folder = run
    start("1101", publication(2, 0))
    f = folder/(BOOKS[key]+DAY+".jsonl")
    if fault == "missing":
        f.unlink()
    elif fault == "newline":
        f.write_bytes(f.read_bytes().rstrip(b"\n"))
    else:
        f.write_bytes(f.read_bytes()+b'{"account"')
    prior = f.read_bytes() if f.exists() else None
    s = start("1102", publication(4, 1), publication(6, 2, True), ready=7)
    assert s[key]["disabled"] and "withheld" in s[key]["warning"]
    assert (f.read_bytes() if f.exists() else None) == prior
    assert all(s[k]["ended"] and not s[k].get("disabled") for k in BOOKS if k != key)


def test_decision_log_recovery_fails_closed_without_touching_other_journals(run):
    start, folder = run
    start("1201", publication(2, 0))
    f = folder/("premium-decisions-"+DAY+".jsonl")
    f.write_bytes(b'{"kind":"interval"}')
    s = start("1202", publication(4, 1), publication(6, 2, True), ready=5)
    assert s["premium"]["disabled"] and s["premium"]["at"] == s["at"]
    assert "incomplete" in s["premium"]["warning"]
    assert f.read_bytes() == b'{"kind":"interval"}'
    assert all(s[k]["ended"] for k in BOOKS)


def test_late_snapshot_cannot_duplicate_final_journal_receipts(run):
    start, folder = run
    first = start("1301", publication(2, 0))
    end = start("1302", publication(4, 1), publication(6, 1.5, True))
    journal = {p.name: p.read_bytes() for p in folder.glob("*.jsonl")}
    # The atomic dashboard swap lost a race against the prior process exiting.
    (folder/"current.json").write_text(json.dumps(first), encoding="utf-8")
    latest = start("1303", publication(8, 2, True))
    assert latest["premium"]["closedAt"] == end["at"]
    assert latest["premium"]["ended"]
    assert all(latest[k]["ended"] and not latest[k].get("disabled") for k in BOOKS)
    assert {p.name: p.read_bytes() for p in folder.glob("*.jsonl")} == journal
