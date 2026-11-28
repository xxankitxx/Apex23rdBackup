"""r2_tod_fade_council finalist F3 "council_am_hmm": F1 with the regime agent's HMM calm-state fade (gen_hmm_fadecalm:
the 10-min 0.2-sigma stretch faded only when the hand-set 2-state HMM says P(busy) < 0.3) in place of the plain S10
fade, on normal and expiry days. Everything else as F1."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import council

SPEC = {"normal": [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00"), ("thr", "09:45", "13:00"), ("hmm", "09:45", "13:00"), ("xf", "09:45", "13:00")],
        "expiry": [("f3rt", "09:45", "13:00"), ("hmm", "09:45", "13:00")]}
signals = council.make(SPEC, tag="amhmm")
