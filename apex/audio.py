"""
Audio alerts, played from the ENGINE on the PC speaker (a browser tab can be muted or hidden; this cannot).

2 Nov 2026 (owner: "no unnecessary sound if there was no event like an entry"): a sound plays ONLY when the
champion book trades, and once when the day is learned. The Triangle "armed" chime, the straddle-spike chime
and the browser's commentary beeps are gone — none of them is a trade.

Cues (original chiptune-style synthesis, loud, nothing borrowed from any game or other project):
  entry — power-up: a fast rising major arpeggio that lands on a held top note   (the champion BOUGHT)
  win   — fanfare: three short hits, a long fifth, then a sustained major chord   (SOLD in profit)
  loss  — game over: four descending notes, the last one sagging and wobbling    (SOLD at a loss)
  learn — stage clear: a bright two-bell chime with a sparkle on top             (the day was learned)

7 Dec 2026 (owner: "the sound for entry trigger is feeble, I want a very loud sound ... a very loud and different
sound whenever such a growth-event occurs ... download any good mp3"): two recorded alarms replace / join the
synthesised cues. Both are from mixkit.co (Mixkit Sound Effects Free License), cut, made mono, compressed and limited
to full scale with ffmpeg, and kept in apex/static/sounds as .wav (engine) and .mp3 (browser):
  entry   — entry_alarm:   "Vintage warning alarm" (mixkit 990), first 3.0 s: a fast high beeping at 1.3 kHz
  premium — premium_alarm: "Emergency alert alarm" (mixkit 1007), 4.2 s: a continuous two-tone alert
            (an option near the money is growing while the index is at the same level, apex/engine/revisit.py)
10 Dec 2026 (owner: "a new sound which is loud for a trade taken ... heard from very far" and "a better and a
different sound for a new entry in [the premium panel] ... not too long"): both files replaced, again from mixkit.co
(Mixkit Sound Effects Free License), mono, limited hard to full scale with ffmpeg:
  entry   — trade_alarm:   "Morning clock alarm" (mixkit 1003), 4.0 s: a ringing alarm bell, strongest near 1.1 kHz,
            about 2 dB louder on average than the 7 Dec file (it is at the limit of the file format)
  premium — premium_chime: "Digital clock digital alarm buzzer" (mixkit 992), first 1.5 s: two half-second buzzes
            near 3.9 kHz, nothing like the bell
10 Dec 2026, evening (owner: "I don't like the sound for Trade taken. It should have been something meaningful but
still ... heard from far"): entry is now trade_bell_voice, 4.1 s: a fast ringing bell (mixkit 586 "Attention bell
ding", cut and repeated nine times) and then a voice saying "Trade taken" twice (Windows' own speech voice, made on
this PC). Mean level -9.2 dB: the bell part is as loud as before, the voice part is quieter than a pure alarm.
The earlier files (entry_alarm, premium_alarm, trade_alarm) stay in the folder, unused.
29 Dec 2026 (owner: keep the loud opening, but in place of "Trade taken" say "Aye bhaai, Call utha Call utha. Jaldi kar"
for a CE bought and "Aye bhaai, Put utha Put utha. Jaldi kar" for a PE bought, "too loud", Indian accent, urgent): two more
files, call_utha and put_utha (.wav for the engine, .mp3 for the browser), about 4.8 s each: the first 2.2 s of
trade_bell_voice unchanged, then the line spoken by an ElevenLabs Hindi voice ("Gautam"), compressed and driven to full
scale (voice part about -7 dB mean against -13 dB for the old "Trade taken"). play("entry") picks the file by the side
of the trade just bought; trade_bell_voice stays as the entry sound when the side is not known or a file is missing.
29 Dec 2026, later (owner: a loud line in "the original voice", "during a stoploss. Not during a trailing stop loss but
when it makes a loss"; the owner then chose the clip): stoploss_line (.wav and .mp3), 5.5 s, cut from two YouTube shorts
the owner named: 9.3 to 10.5 s of the first, then the second with its 2.3 s silent pause shortened to a quarter second,
driven to full scale. (The first choice, "Arre maalik woh thoda sa galti ho gayi", is kept only as a sample in
research/sound29dec.) play("loss") becomes this cue
when the trade just closed was sold by its stop-loss: its reason begins "STOP" or "COUNCIL SL" (is_stop_loss). Trail,
lock, stall and time exits that lose keep the synthesised loss cue, which is also the fallback if the file is missing.
29 Dec 2026, later still (owner: a clip "very loud but very clear and not garbled ... for when the trade comes out with
a profit while trailing"): trail_win (.wav and .mp3), 6.7 s, 50.0 to 56.7 s of the YouTube video the owner named (the
phrase three times, without the line before and after it), raised with a gentle compressor and limiter instead of the
hard drive used on the voice lines, so it stays clear (about -8 dB mean). play("win") becomes this cue when the trade
just closed was sold by a trailing stop or a lock (is_trailing_exit: "TRAIL ...", "LOCK ...", "COUNCIL FWD_TRAIL",
"COUNCIL BE_LOCK", "STALL_LOCK ..."). Targets, time exits and booked levels keep the fanfare, also the fallback.
29 Dec 2026, last (owner: "for profit and target booking" the Dhan-te-nan riff, then an urgent Hindi line to book the
profit, then a cash register; "very beautiful and loud", not "awkward to hear"): profit_booked (.wav and .mp3), 9.6 s:
44.25 to 48.5 s of the YouTube video the owner named (gentle compressor and limiter), then "Turant book kar le bhai,
laalach mat kar! Exit button dabaa, nikal jaldi!" in the same ElevenLabs voice as the entry lines (driven less hard, at
the music's level), then an ElevenLabs cash-register effect. It is the recorded "win" cue: every exit in profit plays
it except a trailing stop or a lock, which plays trail_win. The synthesised fanfare is the fallback for both.
Most of their energy sits between 1 and 5 kHz, where small speakers and the ear are strongest. If a file is missing
the synthesised cue plays instead.

Each cue is rendered once at init() with numpy at 44.1 kHz, peak-normalised and soft-clipped (loud, no
distortion). The browser (static/app.js, sfx()) plays the same four recipes through Web Audio.
Set config.AUDIO = False to silence the engine entirely.
"""
import math
import threading

import numpy as np

from . import config

SR = 44100

# Note names -> Hz (equal temperament, A4 = 440)
_NOTE = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1, "A": 0, "A#": 1, "B": 2}


def hz(name):
    """C5 -> 523.25, F#4 -> 369.99"""
    octave = int(name[-1])
    return 440.0 * 2 ** ((_NOTE[name[:-1]] + 12 * (octave - 4)) / 12.0)


def _wave(kind, phase):
    """phase in cycles; square and saw are softened with a little sine (less harsh at volume)."""
    x = phase - np.floor(phase)
    if kind == "square":
        return np.where(x < 0.5, 1.0, -1.0) * 0.8 + 0.2 * np.sin(2 * np.pi * x)
    if kind == "triangle":
        return 4.0 * np.abs(x - 0.5) - 1.0
    if kind == "saw":
        return (2.0 * x - 1.0) * 0.85 + 0.15 * np.sin(2 * np.pi * x)
    return np.sin(2 * np.pi * x)


def voice(freq, ms, kind="square", gain=0.5, attack_ms=4.0, decay=1.0, slide=0.0, vib_hz=0.0, vib=0.0, sr=SR):
    """One note: freq (Hz, gliding to freq*(1+slide) over its length), ms long.
    decay: 0 = flat sustain, 1 = fades to ~0 by the end; vib = fractional pitch wobble at vib_hz."""
    n = max(2, int(sr * ms / 1000.0))
    t = np.arange(n) / sr
    f = freq * (1.0 + slide * t / t[-1])
    if vib and vib_hz:
        f = f * (1.0 + vib * np.sin(2 * np.pi * vib_hz * t))
    phase = np.cumsum(f) / sr
    env = np.minimum(1.0, t / max(1e-4, attack_ms / 1000.0))
    if decay > 0:
        env = env * np.exp(-decay * 5.0 * t / t[-1])
    tail = min(n, int(sr * 0.004))
    env[-tail:] = env[-tail:] * np.linspace(1.0, 0.0, tail)          # click-free end
    return gain * env * _wave(kind, phase)


def _render(parts, total_ms, sr=SR):
    """parts: [(start_ms, samples)]; mixed, peak-normalised and soft-clipped; 16-bit mono bytes."""
    out = np.zeros(int(sr * total_ms / 1000.0) + 1)
    for start_ms, snd in parts:
        i = int(sr * start_ms / 1000.0)
        j = min(len(out), i + len(snd))
        if j > i:
            out[i:j] += snd[:j - i]
    pk = float(np.max(np.abs(out))) or 1.0
    d = float(getattr(config, "AUDIO_DRIVE", 3.5))                   # 6 Dec (owner: "loud enough"): was 1.6. More drive
    out = np.tanh(d * out / pk) / math.tanh(d)                       # lifts the quiet tail of every note; never clips
    return (out * 32767 * 0.98).astype("<i2").tobytes()


def cue_entry():
    """Power-up: C5 E5 G5 C6 E6 G6 at 48 ms each, then C7 held 320 ms."""
    parts, t = [], 0.0
    for nm in ("C5", "E5", "G5", "C6", "E6", "G6"):
        parts.append((t, voice(hz(nm), 60, "square", 0.55, decay=0.4)))
        parts.append((t, voice(hz(nm) / 2, 60, "triangle", 0.25, decay=0.4)))
        t += 48.0
    parts.append((t, voice(hz("C7"), 320, "square", 0.6, decay=1.0, vib_hz=18.0, vib=0.006)))
    parts.append((t, voice(hz("C6"), 320, "triangle", 0.3, decay=1.0)))
    # 6 Dec: the cue was 0.6 s and easy to miss; the same figure is played twice
    return _render(parts + [(st + t + 380.0, snd) for st, snd in parts], 2 * (t + 380) )


def cue_win():
    """Fanfare: C5 C5 C5 . G5 (long), then a C-major chord with a shimmer on top."""
    parts = []
    for start in (0.0, 130.0, 260.0):
        parts.append((start, voice(hz("C5"), 110, "square", 0.5, decay=0.6)))
        parts.append((start, voice(hz("C4"), 110, "triangle", 0.3, decay=0.6)))
    parts.append((420.0, voice(hz("G5"), 380, "square", 0.55, decay=0.35)))
    parts.append((420.0, voice(hz("G4"), 380, "triangle", 0.3, decay=0.35)))
    for nm, g in (("C5", 0.32), ("E5", 0.28), ("G5", 0.28), ("C6", 0.34)):
        parts.append((800.0, voice(hz(nm), 700, "square", g, decay=0.9, vib_hz=6.0, vib=0.004)))
    parts.append((800.0, voice(hz("C4"), 700, "triangle", 0.35, decay=0.9)))
    parts.append((860.0, voice(hz("E6"), 500, "sine", 0.22, decay=1.0)))
    return _render(parts, 1520)


def cue_loss():
    """Game over: E5 C5 A4, then F#4 sagging a third and wobbling, saw over a sub bass."""
    parts, t = [], 0.0
    for nm in ("E5", "C5", "A4"):
        parts.append((t, voice(hz(nm), 200, "saw", 0.5, decay=0.5)))
        parts.append((t, voice(hz(nm) / 2, 200, "square", 0.3, decay=0.5)))
        t += 210.0
    parts.append((t, voice(hz("F#4"), 560, "saw", 0.55, decay=0.8, slide=-0.18, vib_hz=7.0, vib=0.02)))
    parts.append((t, voice(hz("F#3"), 560, "square", 0.35, decay=0.8, slide=-0.18)))
    parts.append((t, voice(hz("F#2"), 560, "sine", 0.4, decay=0.8, slide=-0.18)))
    return _render(parts, t + 580)


def cue_learn():
    """Stage clear: A5 then D6 bells, an E6/A6 sparkle on top."""
    parts = []
    for start, nm, g in ((0.0, "A5", 0.5), (160.0, "D6", 0.5), (320.0, "E6", 0.3), (400.0, "A6", 0.3)):
        parts.append((start, voice(hz(nm), 520, "sine", g, decay=1.0)))
        parts.append((start, voice(hz(nm) * 2, 260, "sine", g * 0.35, decay=1.0)))
        parts.append((start, voice(hz(nm) * 3, 160, "sine", g * 0.15, decay=1.0)))
    return _render(parts, 980)


def cue_premium():
    """Fallback when premium_alarm.wav is missing: a two-tone siren, four swings."""
    parts, t = [], 0.0
    for _ in range(4):
        parts.append((t, voice(hz("A5"), 190, "square", 0.6, decay=0.1)))
        parts.append((t + 190.0, voice(hz("E6"), 190, "square", 0.6, decay=0.1)))
        t += 380.0
    return _render(parts, t)


CUES = {"entry": cue_entry, "win": cue_win, "loss": cue_loss, "learn": cue_learn, "premium": cue_premium,
        "entry_ce": cue_entry, "entry_pe": cue_entry,                            # 29 Dec: a call bought, a put bought
        "stoploss": cue_loss,                                                    # 29 Dec: sold by the stop-loss at a loss
        "trailwin": cue_win}                                                     # 29 Dec: sold in profit by a trail or a lock
FILES = {"entry": "trade_bell_voice.wav", "premium": "premium_chime.wav",        # recorded alarms, louder than any synth cue
         "entry_ce": "call_utha.wav", "entry_pe": "put_utha.wav", "stoploss": "stoploss_line.wav",
         "trailwin": "trail_win.wav", "win": "profit_booked.wav"}
SIDE_CUE = {"CE": "entry_ce", "PE": "entry_pe"}


def recorded(kind):
    """the recorded alarm for this cue as mono 16-bit bytes at SR, or None (no file, or not a 16-bit PCM wav)."""
    import os
    import wave
    name = FILES.get(kind)
    if not name:
        return None
    try:
        with wave.open(os.path.join(config.STATIC_DIR, "sounds", name), "rb") as w:
            if w.getsampwidth() != 2:
                return None
            a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
            if w.getnchannels() > 1:
                a = a.reshape(-1, w.getnchannels()).mean(axis=1)
            if w.getframerate() != SR:
                n = int(len(a) * SR / w.getframerate())
                a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
        return a.astype("<i2").tobytes() if len(a) else None
    except (OSError, wave.Error, EOFError, ValueError):
        return None


def sound_bytes(kind):
    """what plays for this cue: the recorded alarm when there is one, else the synthesised cue."""
    return recorded(kind) or (recorded("entry") if kind in SIDE_CUE.values() else None) or CUES[kind]()


def entry_kind(side):
    """the entry cue for an option side: "CE" -> the call line, "PE" -> the put line, anything else -> the plain one."""
    return SIDE_CUE.get(str(side or "").strip().upper(), "entry")


def is_stop_loss(reason):
    """True when an exit reason is the stop-loss itself: "STOP (premium -10.3 %)", "STOP", "COUNCIL SL". Not a trail,
    a lock, a stall or a time exit ("TRAIL ...", "LOCK ...", "COUNCIL FWD_TRAIL", "COUNCIL STALL", "TIME ...")."""
    import re
    return bool(re.match(r"\s*(?:STOP|COUNCIL SL)\b", str(reason or "")))


def is_trailing_exit(reason):
    """True when an exit reason is a trailing stop or a profit lock: "TRAIL", "TRAIL (locked 4 % ...)", "LOCK (60 fell
    11 % from best 68 ...)", "STALL_LOCK (...)", "COUNCIL FWD_TRAIL", "COUNCIL BE_LOCK". Not a stop-loss, a target, a
    time exit, a stall or a booked level."""
    import re
    return bool(re.match(r"\s*(?:COUNCIL\s+)?(?:[A-Z]+_)*(?:TRAIL|LOCK)(?![A-Za-z_])", str(reason or "")))


def _caller_side(depth=2):
    """the side ("CE"/"PE") of the trade the caller has just bought, or None. The engine calls play("entry") with no
    side, straight after it has built the trade as a local named x or pos (apex/engine_main.py); the side is read
    from there so the engine's own file does not have to change. Never raises; tests/test_audio.py pins the names."""
    try:
        import sys
        loc = sys._getframe(depth).f_locals
        for name in ("x", "pos"):
            d = loc.get(name)
            if isinstance(d, dict) and str(d.get("rr") or "").upper() in SIDE_CUE:
                return str(d["rr"]).upper()
    except Exception:
        pass
    return None


def _caller_reason(depth=2):
    """the exit reason of the trade the caller has just closed, or None: the engine plays "loss" straight after it
    has the closed trade as a local named t or x (apex/engine_main.py). Never raises; tests/test_audio.py pins it."""
    try:
        import sys
        loc = sys._getframe(depth).f_locals
        for name in ("t", "x"):
            d = loc.get(name)
            if isinstance(d, dict) and d.get("reason"):
                return str(d["reason"])
    except Exception:
        pass
    return None

_ready = False
_sounds = {}
_lock = threading.Lock()


def _open_mixer(pygame):
    """Mono 44.1 kHz exactly as rendered: without allowedchanges=0 SDL opens stereo and a mono buffer plays at
    double speed and half length (the chipmunk bug)."""
    pygame.mixer.init(frequency=SR, size=-16, channels=1, buffer=1024, allowedchanges=0)


def _fit(mono_bytes, got):
    """Match the rendered mono buffer to whatever the mixer actually opened (rate, bits, channels)."""
    rate, size, ch = got
    a = np.frombuffer(mono_bytes, "<i2").astype(float) / 32767.0
    if rate != SR:
        n = int(len(a) * rate / SR)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    if ch > 1:
        a = np.repeat(a[:, None], ch, axis=1).ravel()
    if abs(size) == 8:
        return (a * 127 + (128 if size > 0 else 0)).astype("u1" if size > 0 else "i1").tobytes()
    return (a * 32767).astype("<i2").tobytes() if size < 0 else ((a + 1.0) * 32767).astype("<u2").tobytes()


def init(log=print):
    """Returns a one-line description of what will play, or None if audio is off."""
    global _ready, _log
    if not getattr(config, "AUDIO", True):
        return None
    _log = log
    try:
        import pygame
        _open_mixer(pygame)
        got = pygame.mixer.get_init()
        if not got:
            return None
        _build(pygame, got)
        _write_wavs()
        _ready = True
        _start_worker()
        return ", ".join(f"{k} {_sounds[k].get_length():.1f}s{' (recorded alarm)' if recorded(k) else ''}" for k in CUES)
    except Exception as e:
        log(f"audio disabled ({e}); pip install pygame numpy to enable")
        return None


# 15 Dec (owner: "the sound does not play sometimes when another tab of browser is open or something else is open. The
# sound has to be played with priority"). The speaker cue is the one that must never be lost, so:
#   * play() only queues the cue; a worker thread plays it, so the engine's step never waits on the sound device;
#   * the cue is played through Windows' own PlaySound, which uses whatever device is the default NOW. The mixer was
#     opened once in the morning on the device that was the default THEN: after headphones, a screen with speakers, a
#     call or a sleep that device is silent and nothing says so. (Re-opening the mixer before each cue was measured:
#     it holds the engine's thread for about 280 ms. PlaySound holds it for none.)
#   * if Windows will not play it, the mixer plays it (re-opened first if it had been closed);
#   * a failure is written to the engine log (once a minute at most) instead of being swallowed.
_log = print
_mono = {}                 # kind -> rendered mono 16-bit bytes at SR (rendered once)
_wavs = {}                 # kind -> path of the same cue as a .wav, for the Windows fallback
_q = None
_worker = None
_last_warn = [0.0]
played = {"mixer": 0, "windows": 0, "failed": 0, "reopened": 0}      # read by the tests and the engine's log


def _build(pygame, got):
    for kind in CUES:
        if kind not in _mono:
            _mono[kind] = sound_bytes(kind)
        snd = pygame.mixer.Sound(buffer=_fit(_mono[kind], got))
        snd.set_volume(1.0)
        _sounds[kind] = snd


def _write_wavs():
    """the cues as .wav files in the temp folder (never raises): what the Windows fallback plays."""
    import os
    import tempfile
    import wave
    try:
        d = os.path.join(tempfile.gettempdir(), "apex_cues")
        os.makedirs(d, exist_ok=True)
        for kind, b in _mono.items():
            path = os.path.join(d, f"{kind}.wav")
            with wave.open(path, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b)
            _wavs[kind] = path
    except Exception:
        pass


def _warn(msg):
    import time
    if time.time() - _last_warn[0] >= 60.0:
        _last_warn[0] = time.time()
        try:
            _log(f"audio: {msg}")
        except Exception:
            pass


def _mixer_play(kind):
    """The fallback: the mixer as opened this morning (re-opened only if it is closed). True when a channel took the cue."""
    import pygame
    with _lock:
        if not pygame.mixer.get_init():
            _open_mixer(pygame)
            _build(pygame, pygame.mixer.get_init())
            played["reopened"] += 1
        ch = _sounds[kind].play()
        if ch is None:                              # every channel busy: take the oldest one, a cue is never dropped
            ch = pygame.mixer.find_channel(True)
            ch.play(_sounds[kind])
        return ch is not None


def _windows_play(kind):
    """Windows' PlaySound on today's default device; returns when the cue has finished (this worker thread only)."""
    import winsound
    path = _wavs.get(kind)
    if not path:
        return False
    winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_NODEFAULT)
    return True


def _play_now(kind):
    try:
        if _windows_play(kind):
            played["windows"] += 1
            return "windows"
        why = "no sound file for Windows to play"
    except Exception as e:
        why = f"Windows playback failed ({e})"
    try:
        if _mixer_play(kind):
            played["mixer"] += 1
            _warn(f"{why}; '{kind}' was played on the mixer instead")
            return "mixer"
        why += "; the mixer gave no channel"
    except Exception as e:
        why += f"; the mixer failed too ({e})"
    played["failed"] += 1
    _warn(f"'{kind}' COULD NOT BE PLAYED: {why}")
    return None


def _run():
    while True:
        kind = _q.get()
        try:
            _play_now(kind)
        except Exception:
            pass


def _start_worker():
    global _q, _worker
    import queue
    if _worker is not None and _worker.is_alive():
        return
    _q = queue.Queue()
    _worker = threading.Thread(target=_run, name="apex-audio", daemon=True)
    _worker.start()


def play(kind, side=None, reason=None):
    """Non-blocking (the cue is queued for the audio thread); unknown kinds, and anything before init(), are silent.
    29 Dec: an "entry" becomes the call line or the put line by SIDE ("CE"/"PE"), or by the caller's own trade;
    a "loss" becomes the stop-loss line when REASON, or the caller's own closed trade, says the stop-loss sold it;
    a "win" becomes the trailing-profit clip when that reason is a trailing stop or a lock."""
    if kind == "entry":
        kind = entry_kind(side or _caller_side())
    elif kind == "loss" and is_stop_loss(reason or _caller_reason()):
        kind = "stoploss"
    elif kind == "win" and is_trailing_exit(reason or _caller_reason()):
        kind = "trailwin"
    if not _ready or kind not in _sounds:
        return
    try:
        if _worker is None or not _worker.is_alive():
            _start_worker()
        _q.put_nowait(kind)
    except Exception:
        pass
