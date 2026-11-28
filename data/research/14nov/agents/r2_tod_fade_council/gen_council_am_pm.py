"""r2_tod_fade_council finalist F2 "council_am_pm": F1 (gen_council_am.py) plus the afternoon TREND stream:
13:00-14:30 FOLLOW a 60-minute move of 0.5 day-sigmas (tod_regimes S60, one per side per 30 min; default ladder),
on normal and expiry days. Tests whether 13:00-14:30 should go to trend entries instead of fades."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import council

SPEC = {"normal": [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00"), ("thr", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("xf", "09:45", "13:00"),
                   ("s60f", "13:00", "14:30")],
        "expiry": [("f3rt", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("s60f", "13:00", "14:30")]}
signals = council.make(SPEC, tag="ampm")
