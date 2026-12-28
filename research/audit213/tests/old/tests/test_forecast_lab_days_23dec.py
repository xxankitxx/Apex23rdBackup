"""23 Dec: the Lab's daily record was read by three places and written by none."""
import json
from datetime import date

from apex.forecast_lab import core, live


def _state(day="2026-12-23", n=4000.0, **kw):
    z = [0.0] * len(core.H)
    score = {k: list(z) for k in core.Lab(state=None).score}
    score.update(n=[n] * len(core.H), cov=[n * 0.8] * len(core.H), crps=[n] * len(core.H), crps_still=[n * 1.1] * len(core.H),
                 dir_n=[400.0] * len(core.H), dir_hit=[250.0] * len(core.H))
    return dict(day=day, score=score, restarts=1, vol_basis="plain", **kw)


def test_the_record_is_written_and_read_back_as_a_forward_day(tmp_path):
    d = str(tmp_path / "days")
    for i in (16, 17, 18, 21, 22):
        line = live.save_day_record(_state(f"2026-12-{i}"), d, today=date(2026, 12, 23))
        assert "written" in line and "NOT" not in line
    rows = core.read_days(d)
    assert [r["day"] for r in rows] == [f"2026-12-{i}" for i in (16, 17, 18, 21, 22)]
    c = core.cross_day(rows, "2026-12-23")
    assert c["days"] == 5 and c["dir"]["60"]["n_days"] == 5 and c["dir"]["60"]["ok"]


def test_nothing_is_invented_and_a_fuller_record_stays(tmp_path):
    d, t = str(tmp_path / "days"), date(2026, 12, 23)
    for bad in (None, {}, dict(ok=False), _state(n=0.0), _state(day=None), _state("2026-12-25"), _state("2026-12-20"), _state("2026-12-24")):
        assert live.save_day_record(bad, d, today=t) is None              # empty, holiday, Sunday, a day not yet here
    assert not (tmp_path / "days").exists()
    assert live.save_day_record(_state(n=4000.0), d, today=t)
    assert live.save_day_record(_state(n=900.0), d, today=t) is None
    assert live.save_day_record(_state(n=4100.0), d, today=t)
    p = tmp_path / "days" / "2026-12-23.json"
    assert json.loads(p.read_text(encoding="utf-8"))["score"]["n"][0] == 4100.0
    p.write_text("{half", encoding="utf-8")
    assert live.save_day_record(_state(n=50.0), d, today=t) and core.read_days(d)[0]["score"]["n"][0] == 50.0


def test_a_real_state_goes_through_the_lab_itself(tmp_path):
    lab = core.Lab(state=None)
    assert live.save_day_record(lab.to_json(), str(tmp_path)) is None     # a fresh Lab has no day yet
