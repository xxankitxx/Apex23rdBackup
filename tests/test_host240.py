"""Generated supervisor records only. No engine, OS changes, or market input."""
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace
import contextlib

from apex import host_perf as hp


def _samples(obj):
    report = obj["trace"]
    assert len(set(report["fields"])) == len(report["fields"])
    return [dict(zip(report["fields"], row, strict=True)) for row in report["rows"]]


def test_clock_mismatch_power_and_limit_signals_are_aligned(monkeypatch, tmp_path):
    t0 = datetime(2026, 12, 30, 10, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    # Two very different samples. Missing counters must never look like a zero,
    # and two different flag masks must not be averaged.
    values = iter([(2200., 9., 11000., 2.), (459., 18., 6200., 8.),
                   (None, None, None, None), (1300., 11., 0., 0.)])
    power = iter(["battery", "ac", None, "ac"])
    now = SimpleNamespace(t=44.)

    def sample():
        mhz, utility, power_mw, mask = next(values)
        return dict(dict.fromkeys(hp._PATHS), requested_mhz=1700., actual_mhz=mhz,
                    limit_pct=100., utility_pct=utility, package0_mw=power_mw, limit_flags=mask)

    def wait(seconds):
        assert seconds == 5
        now.t += seconds
        return now.t > 64.

    monkeypatch.setattr(hp, "_counters", lambda _: contextlib.nullcontext(sample))
    monkeypatch.setattr(hp, "_power", lambda: next(power))
    monkeypatch.setattr(hp, "time", SimpleNamespace(perf_counter=lambda: now.t))
    stop = SimpleNamespace(wait=wait, is_set=lambda: False)
    hp.record(stop, tmp_path, lambda: t0 + timedelta(seconds=now.t))
    path = tmp_path / "host_perf_2026-12-30.jsonl"
    first, second = map(json.loads, path.read_text(encoding="utf8").splitlines())
    rows = _samples(first)
    assert len(rows) == first["n"] == 3 and second["n"] == 1
    assert [r["limit_flags"] for r in rows] == [2, 8, None]
    assert "limit_flags" not in first["metrics"]
    assert first["metrics"]["package0_mw"]["median"] == 8600.
    r = rows[1]
    assert r["ist"] == "2026-12-30T10:00:54.000+05:30"
    assert r["interval_s"] == 5 and r["power"] == "ac"
    assert (r["actual_mhz"], r["requested_mhz"], r["limit_pct"]) == (459., 1700., 100.)
    assert (r["utility_pct"], r["package0_mw"]) == (18., 6200.)
    assert rows[-1]["package0_mw"] is None and rows[-1]["power"] is None
    assert _samples(second)[0]["package0_mw"] == 0
    assert _samples(second)[0]["limit_flags"] == 0


def test_optional_provider_unavailable():
    row = dict(dict.fromkeys(hp._PATHS), actual_mhz=500., interval_s=5.123456,
               power="battery", ist="2026-12-30T10:00:00.000+05:30")
    record = hp._summary(123, [row])
    exact, = _samples(record)
    assert exact["interval_s"] == 5.123 and record["metrics"]["interval_s"]["min"] == 5.123456
    for key in ("limit_flags", "requested_mhz", "utility_pct", "package0_mw"):
        assert exact[key] is None
    assert record["metrics"]["utility_pct"]["n"] == 0
    assert exact["actual_mhz"] == 500
    assert hp.SAMPLE_S == 5
