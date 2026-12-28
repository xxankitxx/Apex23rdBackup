"""23 Dec night: the nightly runner after a holiday, and after a run that died half way (research/nightly_all.py).
Stand-in scripts in a tmp folder; nothing here reads or writes the real data folder."""
import json
import os
import sys
import types
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
sys.path.insert(0, str(ROOT / "research" / "forecast_lab"))
import nightly_all as NA  # noqa: E402
import nightly_today as NT  # noqa: E402

THU, FRI, MON = "2026-12-24", "2026-12-25", "2026-12-28"
NAMES = ("lab", "hazard", "noise_band", "fall_levels", "indicators")


class Dies(BaseException):
    """the laptop is shut in the middle of a step"""


@pytest.fixture
def box(tmp_path, monkeypatch):
    """a small repo with five of the steps, tapes, and a runner that writes the ledger as the lab step does"""
    root, data, ticks = tmp_path / "repo", tmp_path / "data", tmp_path / "ticks"
    lab = data / "forecast_lab"
    for d in (lab, ticks, root / "research" / "itm5dec" / "out"):
        d.mkdir(parents=True)
    for name, script, *_ in NA.STEPS:
        if name in NAMES:
            (root / script).parent.mkdir(parents=True, exist_ok=True)
            (root / script).write_text("# stand-in")
    monkeypatch.setattr(NA, "below_normal", lambda: None)
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        monkeypatch.setenv(k, os.environ.get(k, "1"))
    b = types.SimpleNamespace(calls=[], fail=set(), die_at=None)
    (lab / "ledger.jsonl").write_text(json.dumps({"kind": "decision", "day": "2026-12-23"}) + "\n")
    by_script = {os.path.basename(s[1]): s[0] for s in NA.STEPS if s[0] in NAMES}

    def tape(day):
        (ticks / f"{day}.jsonl.gz").write_bytes(b"")
        (root / "research" / "itm5dec" / "out" / f"opt_{day}.npz").write_bytes(b"")

    def runner(cmd, **kw):
        name, day = by_script[os.path.basename(cmd[1])], cmd[-1]
        if b.die_at == name:
            raise Dies()
        b.calls.append(f"{day} {name}")
        if name in b.fail:
            return types.SimpleNamespace(returncode=1)
        if name == "lab":
            with open(lab / "ledger.jsonl", "a") as f:
                f.write(json.dumps({"kind": "decision", "day": day}) + "\n")
        return types.SimpleNamespace(returncode=0)

    def run(day, at="16:30"):
        b.calls.clear()
        now = datetime.strptime(f"{day} {at}", "%Y-%m-%d %H:%M").replace(tzinfo=NA.IST)
        rc = NA.main([], now=now, data=str(data), root=str(root), runner=runner, ticks=str(ticks), sleep=lambda s: None)
        return rc, status()

    def status():
        return json.loads((data / "nightly_status.json").read_text())
    b.tape, b.run, b.status, b.ledger = tape, run, status, lab / "ledger.jsonl"
    return b


def test_christmas_is_not_missed_and_keeps_thursdays_record(box):
    box.tape(THU)
    rc, st = box.run(THU)
    assert rc == 0 and st["outcome"] == "ok" and box.calls == [f"{THU} {n}" for n in NAMES] and st["pending_steps"] == {}
    rc, hol = box.run(FRI)                                  # the scheduled task fires on the holiday: no tape
    assert rc == 0 and box.calls == [] and hol["outcome"] == "ok: nothing to do" and hol["missed_days"] == []
    assert hol["day"] == THU and hol["steps"] == st["steps"] and hol["processed_days"] == [THU]
    assert hol["checked"].startswith(FRI)
    rc, early = box.run(MON, "09:20")                       # a late start on Monday morning is refused, same record
    assert early["outcome"] == "refused: market hours" and early["day"] == THU and early["steps"] == st["steps"]
    box.tape(MON)
    rc, mon = box.run(MON)
    assert rc == 0 and box.calls == [f"{MON} {n}" for n in NAMES] and mon["day"] == MON and "checked" not in mon


def test_a_run_that_died_half_way_is_finished_by_the_next_one(box):
    box.tape(THU)
    box.die_at = "noise_band"
    with pytest.raises(Dies):
        box.run(THU)
    assert set(box.status()["pending_steps"]) == {f"{THU} {n}" for n in ("noise_band", "fall_levels", "indicators")}
    box.die_at = None
    rc, st = box.run(FRI)                                   # only what was not reached, for Thursday
    assert rc == 0 and box.calls == [f"{THU} {n}" for n in ("noise_band", "fall_levels", "indicators")]
    assert st["pending_steps"] == {} and st["outcome"] == "ok" and st["processed_days"] == [THU]
    rc, st = box.run(FRI, "18:00")
    assert box.calls == [] and st["outcome"] == "ok: nothing to do"


def test_the_same_evening_can_finish_it_but_not_before_the_tape_is_complete(box):
    box.tape(MON)
    box.fail = {"indicators"}
    rc, st = box.run(MON)
    assert rc == 1 and set(st["pending_steps"]) == {f"{MON} indicators"}
    box.fail = set()
    rc, st = box.run(MON, "19:00")
    assert rc == 0 and box.calls == [f"{MON} indicators"] and st["pending_steps"] == {}


def test_a_failed_lab_step_leaves_the_whole_day_for_the_next_run(box):
    box.tape(THU)
    box.fail = {"lab"}
    rc, st = box.run(THU)
    assert rc == 1 and set(st["pending_steps"]) == {f"{THU} {n}" for n in NAMES} and st["missed_days"] == [THU]
    assert st["pending_steps"][f"{THU} lab"]["status"] == "fail"
    box.fail = set()
    box.run(FRI)
    assert box.calls == [f"{THU} {n}" for n in NAMES]       # not learned yet: the whole day again


def test_the_evening_report_says_the_live_account_changed_on_24_dec():
    from apex.engine import learning
    tr = [{"ret_pct": 5.0, "pnl_rs": 1.0, "pnl_pts": 1.0}]
    old = learning.shadow_lines({"conductor": {"2026-12-22": tr, "2026-12-23": tr}})
    new = learning.shadow_lines({"conductor": {"2026-12-23": tr, "2026-12-24": tr}})
    assert not any("pair account" in x for x in old)
    at = next(i for i, x in enumerate(new) if x.startswith("| account / book"))
    assert "pair account from 2026-12-24" in new[at - 2] and new[at - 1] == "" and new[at + 1].startswith("|---")
    assert len(new) == len(old) + 2


def test_a_lab_that_fails_after_its_ledger_line_does_not_lose_the_other_steps(box):
    """23 Dec review: the ledger already names the day, so only the pending marks bring the rest back"""
    box.tape(THU)
    box.fail = {"lab"}
    box.run(THU)
    with open(box.ledger, "a") as f:
        f.write(json.dumps({"kind": "decision", "day": THU}) + "\n")
    box.fail = set()
    rc, st = box.run(FRI)
    assert rc == 0 and box.calls == [f"{THU} {n}" for n in NAMES] and st["pending_steps"] == {} and st["outcome"] == "ok"
