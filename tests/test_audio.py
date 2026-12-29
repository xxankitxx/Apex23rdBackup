"""2 Nov 2026: speaker cues exist only for trades of the champion and the day's learning; they are loud and mono."""
import numpy as np

from apex import audio


def test_four_cues_only_trade_events():
    assert set(audio.CUES) == {"entry", "win", "loss", "learn", "premium",      # no "armed", no spike, no commentary
                               "entry_ce", "entry_pe", "stoploss", "trailwin"}  # 29 Dec: entry by side, stop-loss line, trailing profit


def test_cues_are_loud_short_and_click_free():
    for kind, fn in audio.CUES.items():
        a = np.frombuffer(fn(), "<i2").astype(float)
        assert 0.4 <= len(a) / audio.SR <= 1.8, kind                   # a cue, not a jingle
        assert abs(a).max() >= 0.9 * 32767, kind                       # peak-normalised: loud
        assert abs(a[-1]) < 300 and abs(a[0]) < 300, kind              # starts and ends at silence: no click


def test_fit_matches_the_mixer_that_opened():
    mono = audio.cue_entry()
    n = len(mono) // 2
    assert len(audio._fit(mono, (audio.SR, -16, 1))) == 2 * n
    assert len(audio._fit(mono, (audio.SR, -16, 2))) == 4 * n          # stereo: every sample doubled, same length in time
    assert abs(len(audio._fit(mono, (22050, -16, 1))) // 2 - n // 2) <= 1


def test_play_is_silent_before_init_and_for_unknown_kinds():
    audio.play("armed")
    audio.play("entry")


def test_note_table():
    assert abs(audio.hz("A4") - 440.0) < 1e-9
    assert abs(audio.hz("C5") - 523.25) < 0.01
    assert abs(audio.hz("F#4") - 369.99) < 0.01


def test_recorded_alarms_for_entry_and_growth_event():
    """7 Dec, owner: a very loud entry sound and a different very loud one for a growth event. Both files are there,
    mono 16-bit at the engine's rate, at full scale, dense, mostly between 1 and 5 kHz, and not the same sound."""
    import os
    from apex import config
    got = {}
    for kind in ("entry", "premium"):
        for ext in ("wav", "mp3"):
            assert os.path.getsize(os.path.join(config.STATIC_DIR, "sounds", audio.FILES[kind].replace(".wav", "." + ext))) > 20_000
        b = audio.recorded(kind)
        assert b is not None and audio.sound_bytes(kind) == b                  # the engine plays the recording, not the synth
        a = np.frombuffer(b, "<i2").astype(float) / 32767.0
        lo, hi = (2.5, 5.0) if kind == "entry" else (0.8, 2.0)                 # 10 Dec, owner: the premium sound "not too long"
        assert lo <= len(a) / audio.SR <= hi, kind
        assert abs(a).max() >= 0.9, kind
        loud = a[np.abs(a) > 0.02]                                             # the sounding part (the entry alarm beeps)
        assert 20 * np.log10(np.sqrt((loud ** 2).mean())) >= -8.0, kind        # at least as dense as the old synth cues
        f = np.fft.rfftfreq(len(a), 1 / audio.SR); p = np.abs(np.fft.rfft(a)) ** 2
        assert p[(f >= 1000) & (f <= 5000)].sum() / p.sum() >= 0.5, kind       # where small speakers and the ear are strongest
        got[kind] = (len(a), float(f[p.argmax()]))
    assert got["entry"] != got["premium"] and abs(got["entry"][1] - got["premium"][1]) > 200
    assert audio.recorded("loss") is None and audio.sound_bytes("loss") == audio.cue_loss()     # still synthesised (29 Dec: "win" has a file now)
    assert audio.recorded("learn") is None and audio.sound_bytes("learn") == audio.cue_learn()
    for ch in (1, 2):                                                           # fits whatever the mixer opens
        assert len(audio._fit(audio.recorded("premium"), (audio.SR, -16, ch))) == 2 * ch * got["premium"][0]


def test_cue_is_queued_and_falls_back_15dec(monkeypatch):
    """15 Dec (owner: the sound must play with priority): play() only queues; Windows' PlaySound is the main path (today's
    default device), the mixer the fallback; a cue that cannot be played anywhere is counted and logged, never silent."""
    import time
    said = []
    calls = []
    monkeypatch.setattr(audio, "_ready", True)
    monkeypatch.setattr(audio, "_sounds", {k: object() for k in audio.CUES})
    monkeypatch.setattr(audio, "_log", said.append)
    monkeypatch.setattr(audio, "_last_warn", [0.0])
    monkeypatch.setattr(audio, "played", {"mixer": 0, "windows": 0, "failed": 0, "reopened": 0})
    monkeypatch.setattr(audio, "_windows_play", lambda k: calls.append(("win", k)) or True)
    monkeypatch.setattr(audio, "_mixer_play", lambda k: calls.append(("mix", k)) or True)

    def wait(n):
        t = time.time()
        while sum(audio.played.values()) < n and time.time() - t < 3:
            time.sleep(0.01)
    t0 = time.perf_counter()
    audio.play("entry"); audio.play("win"); audio.play("armed")
    assert time.perf_counter() - t0 < 0.05                              # the caller (the engine's step) never waits
    wait(2)
    assert calls == [("win", "entry"), ("win", "win")] and audio.played["windows"] == 2      # in order, unknown kind dropped

    def broken(k):
        raise RuntimeError("no device")
    monkeypatch.setattr(audio, "_windows_play", broken)
    audio.play("loss"); wait(3)
    assert calls[-1] == ("mix", "loss") and audio.played["mixer"] == 1 and "mixer instead" in said[-1]
    monkeypatch.setattr(audio, "_mixer_play", broken)
    monkeypatch.setattr(audio, "_last_warn", [0.0])
    audio.play("learn"); wait(4)
    assert audio.played["failed"] == 1 and "COULD NOT BE PLAYED" in said[-1]
    assert audio._worker.is_alive()                                     # a failure never kills the audio thread


# ---- 29 Dec, owner: "Aye bhaai, Call utha Call utha. Jaldi kar" for a CE bought, "... Put utha ..." for a PE bought ----

def _wav(name):
    import os, wave
    import numpy as np
    with wave.open(os.path.join(audio.config.STATIC_DIR, "sounds", name), "rb") as w:
        assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, audio.SR)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768.0


def test_call_and_put_files_keep_the_opening_and_are_louder_than_the_old_voice():
    import os
    import numpy as np
    old = _wav("trade_bell_voice.wav")
    cut = int(2.0 * audio.SR)
    rms = lambda a: float(np.sqrt((a ** 2).mean()))
    for name in ("call_utha", "put_utha"):
        a = _wav(name + ".wav")
        assert 4.0 < len(a) / audio.SR < 5.5
        assert np.max(np.abs(a[:cut] - old[:cut])) < 3 / 32768               # the loud opening the owner likes, untouched
        assert np.max(np.abs(a)) <= 1.0 and rms(a[int(2.4 * audio.SR):]) > 1.5 * rms(old[int(2.4 * audio.SR):])
        assert os.path.getsize(os.path.join(audio.config.STATIC_DIR, "sounds", name + ".mp3")) > 50_000   # the browser's copy
    assert not np.array_equal(_wav("call_utha.wav"), _wav("put_utha.wav")[:len(_wav("call_utha.wav"))])
    assert audio.recorded("entry_ce") and audio.recorded("entry_pe") and audio.recorded("entry_ce") != audio.recorded("entry_pe")


def test_entry_kind_by_side():
    assert audio.entry_kind("CE") == "entry_ce" and audio.entry_kind("pe") == "entry_pe"
    assert audio.entry_kind(None) == audio.entry_kind("") == audio.entry_kind("FUT") == "entry"


def _queued(monkeypatch):
    got = []
    monkeypatch.setattr(audio, "_ready", True)
    monkeypatch.setattr(audio, "_sounds", {k: object() for k in audio.CUES})
    monkeypatch.setattr(audio, "_start_worker", lambda: None)
    monkeypatch.setattr(audio, "_worker", type("W", (), {"is_alive": lambda self: True})())
    monkeypatch.setattr(audio, "_q", type("Q", (), {"put_nowait": lambda self, k: got.append(k)})())
    return got


def test_play_entry_takes_the_side_given_or_the_callers_trade(monkeypatch):
    got = _queued(monkeypatch)
    audio.play("entry", "CE"); audio.play("entry", "PE"); audio.play("entry")
    assert got == ["entry_ce", "entry_pe", "entry"]

    def as_the_account_does(rr):                 # engine_main: the trade is a local named x
        x = {"rr": rr, "strike": 25300.0}
        audio.play("entry")
        return x

    def as_the_old_paths_do(rr):                 # engine_main: the trade is a local named pos
        pos = {"rr": rr}
        audio.play("entry")
        return pos

    del got[:]
    as_the_account_does("CE"); as_the_account_does("PE"); as_the_old_paths_do("PE"); as_the_old_paths_do("CE"); as_the_account_does("??")
    assert got == ["entry_ce", "entry_pe", "entry_pe", "entry_ce", "entry"]
    del got[:]
    x = {"rr": "CE"}                             # a side in scope must not turn a win into an entry line
    audio.play("win"); audio.play("premium")
    assert got == ["win", "premium"] and x


def test_missing_side_file_falls_back_to_the_plain_entry_alarm(monkeypatch):
    monkeypatch.setitem(audio.FILES, "entry_ce", "no_such_file.wav")
    assert audio.recorded("entry_ce") is None and audio.sound_bytes("entry_ce") == audio.recorded("entry")


def test_every_engine_entry_sound_sits_beside_a_trade_named_x_or_pos():
    """_caller_side reads the side from the caller's local x or pos. If the engine ever plays the entry sound from a
    function that has neither, the call/put line would silently become the plain one: this fails first."""
    import ast, os
    src = open(os.path.join(os.path.dirname(audio.__file__), "engine_main.py"), encoding="utf-8").read()
    sites = 0
    for fn in ast.walk(ast.parse(src)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        inner = {id(n) for sub in ast.walk(fn) if sub is not fn and isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                 for n in ast.walk(sub)}
        own = [n for n in ast.walk(fn) if id(n) not in inner]
        plays = [n for n in own if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "play"
                 and isinstance(n.func.value, ast.Name) and n.func.value.id == "audio"
                 and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "entry" and len(n.args) == 1]
        if not plays:
            continue
        sites += len(plays)
        names = {n.id for n in own if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        assert names & {"x", "pos"}, f"{fn.name}: audio.play('entry') with no local x or pos"
    assert sites == 3


# ---- 29 Dec, owner: a chosen loud line on a stop-loss that loses; not on a trailing stop ----

def test_stop_loss_reasons():
    for r in ("STOP", "STOP (premium -10.3 %)", "STOP (premium -10.0 %, hard stop -10 %)", "STOP (impulse origin 25650.2)",
              "STOP (filler premium -10.1 %)", "STOP (back through the opening range 25300)", "COUNCIL SL", " COUNCIL SL "):
        assert audio.is_stop_loss(r), r
    for r in ("TRAIL", "TRAIL (locked 5 % at 10:01:02)", "LOCK (60.00 fell 11.8 % from best 68.00; armed)", "COUNCIL FWD_TRAIL",
              "COUNCIL BE_LOCK", "COUNCIL STALL", "COUNCIL STALL_LOCK", "COUNCIL SLOW", "STOPPED", "TIME (max hold 30 min)",
              "TARGET (premium +20.2 %)", "COUNCIL TP", "BOOK at 25800", "", None):
        assert not audio.is_stop_loss(r), r


def test_stop_loss_file_is_loud_and_short():
    import numpy as np
    a = _wav("stoploss_line.wav")
    assert 4.5 < len(a) / audio.SR < 6.5 and np.max(np.abs(a)) <= 1.0
    assert np.max(np.abs(a)) > 0.95 and float(np.sqrt((a ** 2).mean())) > 0.35  # full scale; about -7 dB mean with its pauses
    assert audio.recorded("stoploss") and audio.recorded("stoploss") != audio.recorded("entry")


def test_loss_becomes_the_stop_loss_line_only_for_a_stop_loss(monkeypatch):
    got = _queued(monkeypatch)
    audio.play("loss", reason="STOP (premium -10.2 %)"); audio.play("loss", reason="COUNCIL FWD_TRAIL"); audio.play("loss")
    assert got == ["stoploss", "loss", "loss"]

    def old_paths(reason, cue):                  # engine_main: the closed trade is a local named t
        t = {"reason": reason, "pnl_pts": -3.0}
        audio.play(cue)
        return t

    def the_account(reason, cue):                # engine_main: the closed trade is a local named x
        x = {"reason": reason, "net_rs": -900.0}
        audio.play(cue)
        return x

    del got[:]
    old_paths("STOP (premium -10.4 %)", "loss"); the_account("COUNCIL SL", "loss"); the_account("STOP (premium -10 %, hard stop -10 %)", "loss")
    old_paths("TRAIL (locked 4 % at 10:02:03)", "loss"); the_account("LOCK (60 fell 11 % from best 68)", "loss"); the_account("TIME (max hold 30 min)", "loss")
    assert got == ["stoploss", "stoploss", "stoploss", "loss", "loss", "loss"]
    del got[:]
    the_account("STOP (premium +0.4 %)", "win"); old_paths("COUNCIL SL", "win")       # a stop that still made money is a win
    assert got == ["win", "win"]


def test_missing_stop_loss_file_falls_back_to_the_loss_cue(monkeypatch):
    monkeypatch.setitem(audio.FILES, "stoploss", "no_such_file.wav")
    assert audio.recorded("stoploss") is None and audio.sound_bytes("stoploss") == audio.cue_loss()


def test_every_engine_loss_sound_sits_beside_a_closed_trade_named_t_or_x():
    """_caller_reason reads the exit reason from the caller's local t or x. If the engine ever plays the loss sound
    from a function that has neither, the stop-loss line would silently become the plain loss cue: this fails first."""
    import ast, os
    src = open(os.path.join(os.path.dirname(audio.__file__), "engine_main.py"), encoding="utf-8").read()
    sites = 0
    for fn in ast.walk(ast.parse(src)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        inner = {id(n) for sub in ast.walk(fn) if sub is not fn and isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                 for n in ast.walk(sub)}
        own = [n for n in ast.walk(fn) if id(n) not in inner]
        plays = [n for n in own if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "play"
                 and isinstance(n.func.value, ast.Name) and n.func.value.id == "audio" and len(n.args) == 1
                 and any(isinstance(c, ast.Constant) and c.value == "loss" for c in ast.walk(n.args[0]))]
        if not plays:
            continue
        sites += len(plays)
        names = {n.id for n in own if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | {a.arg for a in fn.args.args}
        for call in plays:                                   # the reason must come from the very dict the cue is decided on
            used = {n.value.id for n in ast.walk(call.args[0]) if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)}
            assert used & {"t", "x"} and used <= names | {"t", "x"}, f"{fn.name}: loss cue not decided on a trade named t or x"
    assert sites == 3


def test_the_accounts_real_exit_line_carries_the_reason_the_page_reads():
    """The page decides the stop-loss line from the engine's own EXIT text (app.js stopLossExit). Build that text with
    the engine's function for real recorded trades and check the page's pattern agrees with is_stop_loss on each."""
    import glob, json, os, re
    from apex.engine_main import conductor_exit_text
    page = re.compile(r"· (?:STOP|COUNCIL SL)(?![A-Za-z_])")                    # the same pattern as app.js stopLossExit
    trail = re.compile(r"· (?:COUNCIL )?(?:[A-Z]+_)*(?:TRAIL|LOCK)(?![A-Za-z_])")          # the same pattern as app.js trailingExit
    trails = {True: 0, False: 0}
    js = open(os.path.join(os.path.dirname(audio.__file__), "static", "app.js"), encoding="utf-8").read()
    assert "/· (?:STOP|COUNCIL SL)(?![A-Za-z_])/" in js
    assert "/· (?:COUNCIL )?(?:[A-Z]+_)*(?:TRAIL|LOCK)(?![A-Za-z_])/" in js
    seen = {True: 0, False: 0}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(audio.__file__), "..", "data", "paper", "2026-12-*.json")))[-12:]:
        for t in (json.load(open(f, encoding="utf-8")).get("conductor") or {}).get("trades", []):
            if not t.get("reason"):
                continue
            text = conductor_exit_text(t, 100000.0)
            assert bool(page.search(text)) == audio.is_stop_loss(t["reason"]), text
            seen[audio.is_stop_loss(t["reason"])] += 1
            assert bool(trail.search(text)) == audio.is_trailing_exit(t["reason"]), text
            trails[audio.is_trailing_exit(t["reason"])] += 1
    assert seen[True] >= 5 and seen[False] >= 5                                # both kinds were really checked
    assert trails[True] >= 5 and trails[False] >= 5


# ---- 29 Dec, owner: a chosen clip "for when the trade comes out with a profit while trailing" ----

def test_trailing_exit_reasons():
    for r in ("TRAIL", "TRAIL (locked 4 % at 10:02:03)", "TRAIL (kept 60 % of a 12 % peak gain, 30s average)",
              "LOCK (60.00 fell 11.8 % from best 68.00; armed 18 % at 11:21:07)", "STALL_LOCK (kept 50 % of a 9 % peak gain)",
              "COUNCIL FWD_TRAIL", "COUNCIL RENT_TRAIL", "COUNCIL PREM_TRAIL", "COUNCIL EXP_TRAIL", "COUNCIL BE_LOCK",
              "COUNCIL STALL_LOCK", "COUNCIL RAMP_LOCK", "COUNCIL HALF_LOCK"):
        assert audio.is_trailing_exit(r) and not audio.is_stop_loss(r), r
    for r in ("STOP (premium -10.3 %)", "COUNCIL SL", "TARGET (premium +20.2 %)", "COUNCIL TP", "TIME (max hold 30 min)",
              "COUNCIL TIME", "COUNCIL STALL", "COUNCIL BE", "COUNCIL GIVEBACK", "BOOK at 25800 25800.0", "EARLY_CUSHION",
              "TRAILER", "LOCKED", "COUNCIL TRAILING", "", None):
        assert not audio.is_trailing_exit(r), r


def test_trailing_profit_file_is_loud_clear_and_distinct():
    import numpy as np
    a = _wav("trail_win.wav")
    assert 5.5 < len(a) / audio.SR < 8.0 and 0.9 < np.max(np.abs(a)) <= 1.0
    assert float(np.sqrt((a ** 2).mean())) > 0.3                                # about -8 dB mean
    assert (np.abs(a) > 0.969).mean() < 0.01                                   # limited gently, not flattened: "not garbled"
    assert audio.recorded("trailwin") and audio.recorded("trailwin") != audio.recorded("stoploss")


def test_win_becomes_the_trailing_clip_only_for_a_profit_by_a_trail_or_lock(monkeypatch):
    got = _queued(monkeypatch)
    audio.play("win", reason="LOCK (60 fell 11 % from best 68)"); audio.play("win", reason="TARGET (premium +20.2 %)"); audio.play("win")
    assert got == ["trailwin", "win", "win"]

    def old_paths(reason, cue):
        t = {"reason": reason, "pnl_pts": 4.0}
        audio.play(cue)
        return t

    def the_account(reason, cue):
        x = {"reason": reason, "net_rs": 900.0}
        audio.play(cue)
        return x

    del got[:]
    the_account("LOCK (167.60 fell 10.1 % from best 186.40; armed 18 %)", "win"); old_paths("TRAIL (locked 4 % at 10:02:03)", "win")
    the_account("COUNCIL FWD_TRAIL", "win"); the_account("TARGET (premium +21.0 %)", "win"); old_paths("TIME (max hold 30 min)", "win")
    the_account("COUNCIL FWD_TRAIL", "loss"); old_paths("TRAIL", "loss")                  # a trail that lost: the plain loss cue
    the_account("STOP (premium -10.2 %)", "loss")
    assert got == ["trailwin", "trailwin", "trailwin", "win", "win", "loss", "loss", "stoploss"]


def test_profit_file_is_the_win_cue_loud_and_balanced():
    """29 Dec, owner: Dhan-te-nan, then the "book the profit" line, then a cash register, for profit and target booking."""
    import os
    import numpy as np
    a = _wav("profit_booked.wav")
    assert 8.5 < len(a) / audio.SR < 11.0 and 0.9 < np.max(np.abs(a)) <= 1.0
    rms = lambda z: float(np.sqrt((z ** 2).mean()))
    music, voice = rms(a[int(0.5 * audio.SR):int(4.0 * audio.SR)]), rms(a[int(4.6 * audio.SR):int(8.0 * audio.SR)])
    assert music > 0.25 and voice > 0.25 and 0.6 < music / voice < 1.6          # neither part jumps out of the other
    assert rms(a[:int(0.05 * audio.SR)]) > 0.1                                 # starts on the beat, no slow swell
    assert os.path.getsize(os.path.join(audio.config.STATIC_DIR, "sounds", "profit_booked.mp3")) > 100_000
    assert audio.recorded("win") and audio.sound_bytes("win") == audio.recorded("win") != audio.recorded("trailwin")


def test_a_target_or_time_profit_plays_the_profit_cue_and_a_trail_keeps_its_own(monkeypatch):
    got = _queued(monkeypatch)

    def the_account(reason, cue):
        x = {"reason": reason, "net_rs": 900.0}
        audio.play(cue)
        return x

    for r in ("TARGET (premium +20.2 %)", "BOOK at 25800 25800.0", "TIME (max hold 30 min)", "COUNCIL TP"):
        the_account(r, "win")
    the_account("LOCK (60 fell 11 % from best 68)", "win")
    assert got == ["win", "win", "win", "win", "trailwin"]


def test_missing_profit_file_falls_back_to_the_fanfare(monkeypatch):
    monkeypatch.setitem(audio.FILES, "win", "no_such_file.wav")
    assert audio.recorded("win") is None and audio.sound_bytes("win") == audio.cue_win()


def test_missing_trailing_file_falls_back_to_the_fanfare(monkeypatch):
    monkeypatch.setitem(audio.FILES, "trailwin", "no_such_file.wav")
    assert audio.recorded("trailwin") is None and audio.sound_bytes("trailwin") == audio.cue_win()
