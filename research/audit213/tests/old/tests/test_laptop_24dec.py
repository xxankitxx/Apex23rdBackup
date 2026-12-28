"""24 Dec: the laptop warnings (battery, clock), the trade card that blinked, the wrong "pre-open" label."""
import json
import os
import subprocess
from types import SimpleNamespace

import run_apex
from apex import host_perf

STATIC = os.path.join(os.path.dirname(host_perf.__file__), "static")


def _run(text):
    return lambda *a, **k: SimpleNamespace(stdout=text, returncode=0)


def test_the_clock_error_is_read_from_windows():
    assert run_apex.clock_error(_run("The current time is x\n15:52:01, +01.8615565s\n")) == 1.8615565
    assert run_apex.clock_error(_run("15:52:01, -00.2000000s\n")) == -0.2
    assert run_apex.clock_error(_run("15:52:01, error: 0x800705B4\n")) is None

    def late(*a, **k):
        raise subprocess.TimeoutExpired("w32tm", 6)
    assert run_apex.clock_error(late) is None


def test_the_start_up_note_warns_and_never_stops():
    def note(err, bat):
        lines = []
        assert run_apex.laptop_note(lambda: err, lambda: bat, lines.append) is None
        return "\n".join(lines)
    assert "1.9 s SLOW" in note(1.88, None) and "Sync now" in note(1.88, None)
    assert "2.5 s FAST" in note(-2.5, None)
    assert "[PASS]" in note(0.2, None) and "WARN" not in note(0.2, None)
    assert "could not be checked" in note(None, None)
    assert "ON BATTERY (61% left)" in note(0.1, 61) and "left" not in note(0.1, -1)


def test_on_battery_answers_on_this_laptop():
    left = host_perf.on_battery()
    assert left is None or -1 <= left <= 100


def _node(code):
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_the_page_alert_words():
    src = open(os.path.join(STATIC, "app.js"), encoding="utf-8").read()
    fn = src[src.index("function laptopAlert("):src.index("function renderHealth(")]
    got = _node("const nil=x=>x===null||x===undefined;" + fn + """
      console.log(JSON.stringify([null,{},{on_battery:null,lag_s:.7},{on_battery:61,lag_s:.7},{on_battery:-1},
        {on_battery:null,lag_s:-1.8},{on_battery:0,lag_s:-1.8}].map(laptopAlert)))""")
    assert got[:3] == ["", "", ""]
    assert got[3].startswith("LAPTOP ON BATTERY · 61% left") and got[4].startswith("LAPTOP ON BATTERY. Plug")
    assert got[5].startswith("LAPTOP CLOCK IS SLOW") and "BATTERY · 0% left" in got[6] and "CLOCK" in got[6]
    page = open(os.path.join(STATIC, "index.html"), encoding="utf-8").read()
    assert page.count('id="laptopalert"') == 1


def test_a_card_just_newer_than_the_page_stays():
    src = open(os.path.join(STATIC, "panels.js"), encoding="utf-8").read()
    fn = src[src.index("  function matchesFill("):src.index("  function renderAgree(")]
    got = _node("""const reference={active:true,mode:'live',contract:'c',t:100,at:50,side:'CE',strike:1,src:'b',day:'d'};
      const lastStamp={};""" + fn + """
      const card=made=>({ok:true,held:true,made,trade:{name:'c',t_in:50,side:'CE',strike:1,book:'b'}});
      const out=[]; for(const m of [99,101,102.9,103.5,90]){ delete lastStamp.tcard; out.push(matchesFill('tcard',card(m))); }
      console.log(JSON.stringify(out));""")
    assert got == [True, True, True, False, True]


def test_the_label_after_the_open():
    src = open(os.path.join(STATIC, "app.js"), encoding="utf-8").read()
    assert 'PRE: now < open ? "pre-open" : `buys from ${w0}`' in src        # 25 Dec: the chip says from when it may buy
