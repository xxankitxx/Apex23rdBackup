"""2 Nov 2026: speaker cues exist only for trades of the champion and the day's learning; they are loud and mono."""
import numpy as np

from apex import audio


def test_four_cues_only_trade_events():
    assert set(audio.CUES) == {"entry", "win", "loss", "learn", "premium",      # no "armed", no spike, no commentary
                               "entry_ce", "entry_pe"}                          # 29 Dec: the entry cue by side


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
    assert audio.recorded("win") is None and audio.sound_bytes("win") == audio.cue_win()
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
