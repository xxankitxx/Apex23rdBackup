"""30 Dec 2026: mem_day (the owner's memory break, all day), the engine-log fix, and the Memory break panel."""
import json
import os
import subprocess
import sys
from types import SimpleNamespace

import numpy as np

from apex import config
from apex.engine import conductor as cond, enginelog, learning, mempanel, paper
from apex.engine.council import LiveDay, mem_day as MD

DAY, EXP = "2026-12-31", "2027-01-05"


def _file(tmp_path, nxt=None, days=None):
    p = tmp_path / "fall_levels.json"
    p.write_text(json.dumps({"version": 1, "days": days or {}, "next": nxt or {"asof": "2026-12-30", "expiry": EXP, "levels": {}, "high": {}}}), encoding="utf-8")
    return str(p)


def _day(path, n=6000, per_min=600.0, burst=None):
    """25000 CE follows `path` [(row, price)]; 25050 CE and 25000 PE are flat. burst: (first row, last row, per minute)."""
    D = LiveDay(DAY, EXP)
    rate = np.full(n, per_min / 60)
    if burst:
        rate[burst[0]:burst[1]] = burst[2] / 60
    for j, (k, rr, dl) in enumerate(((25000, "CE", 0.62), (25050, "CE", 0.52), (25000, "PE", -0.55))):
        D.col[(k, rr)] = j
        px = np.interp(np.arange(n), [r for r, _ in path], [p for _, p in path]) if j == 0 else np.full(n, 100.0)
        D.ltp[:n, j], D.bid[:n, j], D.ask[:n, j], D.delta[:n, j] = px, px - 0.25, px + 0.25, dl
        D.ttq[:n, j] = np.cumsum(rate if j == 0 else np.full(n, 10.0))
    return D


def _run(D, path, n=6000, pos=None):
    s = type("S", (MD.Strategy,), {"PATH": path})()
    out = []
    for i in range(n):
        a = s.on_second(i, D, pos)
        if a:
            out.append((i, a))
    return s, out


FALL = [(0, 200.0), (600, 200.0), (1500, 120.0), (3000, 120.0), (3300, 245.0), (3420, 250.0), (6000, 250.0)]


def test_a_fall_of_today_is_bought_later_in_the_day_when_it_bursts_twenty_percent_over_its_top(tmp_path):
    s, out = _run(_day(FALL, burst=(3000, 3600, 6000.0)), _file(tmp_path))
    assert len(out) == 1
    i, a = out[0]
    assert i >= 3299 and (i + 1) % 60 == 0 and a[:3] == ("BUY", 25050, "CE")       # after 10:09; the strike nearest the money, not the one that signalled
    assert "25000 CE" in a[3] and "today" in a[3]


def test_no_purchase_without_the_volume_or_before_twenty_percent_over(tmp_path):
    assert _run(_day(FALL), _file(tmp_path))[1] == []                              # the crossing trades no more than the fall did
    low = FALL[:4] + [(3300, 230.0), (6000, 238.0)]
    assert _run(_day(low, burst=(3000, 6000, 6000.0)), _file(tmp_path))[1] == []   # back over the top, 19 % is not enough (30 Dec: the owner's 15-20 % minimum)


def test_older_falls_count_only_while_unbroken(tmp_path):
    lv = {"25000|CE": {"H": 150.0, "vf": 600.0, "fall": 0.4}}
    old = {"25000|CE": {"H": 180.0, "vf": 600.0, "fall": 0.5}, "25050|CE": {"H": 90.0, "vf": 600.0, "fall": 0.5}}
    nxt = {"asof": "2026-12-30", "expiry": EXP, "levels": lv, "high": {"25000|CE": 151.0, "25050|CE": 95.0}}
    f = _file(tmp_path, nxt, {"2026-12-30": {"asof": "2026-12-29", "expiry": EXP, "levels": old, "high": {}}})
    got, why = MD.old_levels(DAY, EXP, f)
    assert why is None and [x["H"] for x in got[(25000, "CE")]] == [150.0, 180.0]
    assert (25050, "CE") not in got                                                # it traded back over 90 on the 30th
    nxt.pop("high")
    assert [x["H"] for x in MD.old_levels(DAY, EXP, _file(tmp_path, nxt))[0][(25000, "CE")]] == [150.0]
    assert MD.old_levels(DAY, EXP, str(tmp_path / "none.json"))[0] == {}           # no file: today's falls still work


def test_the_owners_exit(tmp_path):
    D = _day([(0, 100.0), (6000, 100.0)])
    s = type("S", (MD.Strategy,), {"PATH": _file(tmp_path)})()
    pos = lambda peak: {"j": 0, "entry": 100.0, "i_in": 1, "peak_bid": peak, "st": {}}
    D.bid[100, 0] = 90.0
    assert "stop" in s.on_second(100, D, pos(100.0))[1]
    D.bid[101, 0] = 101.0                                                          # 30 Dec night: held tightly from +3 %, two points under the best
    assert "trail" in s.on_second(101, D, pos(103.0))[1] and s.on_second(101, D, pos(102.9)) is None
    D.bid[103, 0] = 118.0
    assert "trail" in s.on_second(103, D, pos(120.0))[1] and s.on_second(103, D, pos(119.9)) is None
    assert s._floor(100.0, 0.029, False) == (None, None)
    assert round(s._floor(100.0, 0.20, False)[0], 6) == 118.0 and s._floor(100.0, 0.20, False)[1] == "TRAIL +18 %"
    D.bid[102, 0] = 90.1
    assert s.on_second(102, D, pos(100.0)) is None


def test_a_restart_reads_the_missed_minutes_and_does_not_trade_them(tmp_path):
    D = _day(FALL, burst=(3000, 3600, 6000.0))
    s = type("S", (MD.Strategy,), {"PATH": _file(tmp_path)})()
    assert s.on_second(4000, D, None) is None and s.done == 65                     # the burst was before the restart
    assert not s.lv.get((25000, "CE"))                                             # and its fall is used up


def test_registered_on_paper_only():
    names = list(config.VARIANTS)
    assert "mem_day" in names and "mem_brk" in names and "mem_day" in learning.SHADOW_BOOKS and config.validate() == []
    assert "mem_day" not in [m["book"] for m in cond.Conductor(DAY, names, log_dir="").members] and "mem_day" not in cond.account_books(DAY)


def test_a_line_said_by_a_book_reaches_the_file_of_an_engine_run_as_the_program(tmp_path):
    """The fault of 17 to 30 Dec: run as `-m apex.engine_main`, the module is __main__."""
    pk = tmp_path / "apex"
    pk.mkdir()
    (pk / "__init__.py").write_text("")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    (pk / "enginelog.py").write_text(open(os.path.join(root, "apex", "engine", "enginelog.py"), encoding="utf-8").read(), encoding="utf-8")
    (pk / "engine_main.py").write_text("import sys\nLOG=None\ndef log(m):\n    LOG.write(m)\nif __name__=='__main__':\n    LOG=open(sys.argv[1],'w')\n"
                                       "    from apex import enginelog\n    assert enginelog.say('mem_brk: hello')\n    LOG.close()\n    assert 'apex.engine_main' not in sys.modules\n")
    out = tmp_path / "engine.log"
    subprocess.run([sys.executable, "-m", "apex.engine_main", str(out)], cwd=tmp_path, check=True)
    assert out.read_text() == "mem_brk: hello"
    src = "".join(open(os.path.join(root, "apex", "engine", "council", f), encoding="utf-8").read() for f in ("__init__.py", "mem_brk.py", "mem_day.py"))
    assert "engine_main import log" not in src


def test_the_panel_view_and_the_record(tmp_path):
    f = _file(tmp_path, {"asof": "2026-12-30", "expiry": EXP, "levels": {"25000|CE": {"H": 100.0, "vf": 600.0, "fall": 0.4}}, "high": {}})
    D = _day([(0, 80.0), (6000, 80.0)])
    s = type("S", (MD.Strategy,), {"PATH": f})()
    s.on_second(200, D, None)
    t = {"rr": "CE", "strike": 25000.0, "t_in": 1.0, "entry": 100.0, "exit": 90.0, "ret_pct": -10.3, "reason": "stop"}
    books = {"mem_day": SimpleNamespace(trades=[t], pos=None), "mem_brk": SimpleNamespace(trades=[], pos=None)}
    v = mempanel.view(DAY, EXP, D, 200, books, {"mem_day": SimpleNamespace(strat=s)})
    a = {r["book"]: r for r in v["books"]}["mem_day"]
    assert a["state"] == "armed" and a["levels"] == 1 and a["near"][0]["trigger"] == 120.0 and a["near"][0]["away"] == 50.0
    p = str(tmp_path / "rec.json")
    mempanel.record(v, p)
    v = mempanel.record(mempanel.view(DAY, EXP, D, 200, books, {}), p)              # a second minute does not count it twice
    assert {r["book"]: r for r in v["books"]}["mem_day"]["record"] == {"since": DAY, "sessions": 1, "trades": 1, "lost": 1, "won": 0, "avg": -10.3}
    json.dumps(v, allow_nan=False)


def _restarted(tmp_path, cut, D, f):
    """The day run to `cut`, saved with the books, and a new engine from there whose earlier rows are gone."""
    S = type("S", (MD.Strategy,), {"PATH": f})
    a, book = S(), paper.Book("mem_day", {"capital": 100000.0}, DAY)
    a.ctl = book.ctl
    for i in range(cut):
        a.on_second(i, D, None)
    book2 = paper.Book.from_json(json.loads(json.dumps(book.to_json())))
    D2 = _day(FALL, burst=(3000, 3600, 6000.0))
    for x in (D2.ltp, D2.bid, D2.ask, D2.delta, D2.ttq):
        x[:cut] = np.nan
    b = S()
    b.ctl = book2.ctl
    return a, b, D2


def test_a_restart_keeps_the_falls_of_today_from_before_it(tmp_path):
    # 31 Dec: without this the new engine knew nothing of the fall from 200 and missed (or misjudged) the burst over its top
    f = _file(tmp_path)
    a, b, D2 = _restarted(tmp_path, 2400, _day(FALL, burst=(3000, 3600, 6000.0)), f)
    out = [(i, x) for i in range(2400, 6000) for x in [b.on_second(i, D2, None)] if x]
    _, whole = _run(_day(FALL, burst=(3000, 3600, 6000.0)), f)
    assert out == whole and len(out) == 1


def test_a_restart_does_not_use_a_fall_twice(tmp_path):
    f = _file(tmp_path, {"asof": "2026-12-30", "expiry": EXP, "levels": {"25000|CE": {"H": 200.0, "vf": 600.0, "fall": 0.4}}, "high": {}})
    a, b, D2 = _restarted(tmp_path, 3480, _day(FALL, burst=(3000, 3600, 6000.0)), f)
    assert not a.lv.get((25000, "CE"))                                             # used before the restart
    b.on_second(3540, D2, None)
    assert not b.lv.get((25000, "CE")) and b.done >= a.done


def test_a_damaged_or_other_day_state_is_not_used(tmp_path):
    for bad in ("{", '{"day": "2026-12-30"}', json.dumps({"day": DAY, "expiry": EXP})):
        s = type("S", (MD.Strategy,), {"PATH": _file(tmp_path)})()
        s.ctl = {"md": bad}
        s.on_second(200, _day([(0, 80.0), (6000, 80.0)]), None)
        assert s.done == 2


def test_a_locked_or_damaged_record_is_never_written_over(tmp_path):
    p = tmp_path / "rec.json"
    p.write_text('{"days": {"2026-12-17"', encoding="utf-8")
    v = mempanel.record({"day": DAY, "books": [{"book": "mem_day", "trades": []}]}, str(p))
    assert "record" not in v["books"][0] and p.read_text(encoding="utf-8") == '{"days": {"2026-12-17"'
