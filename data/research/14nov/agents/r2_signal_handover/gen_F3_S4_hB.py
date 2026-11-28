"""FINALIST F3 (r2_signal_handover): rule B alone on the four-family pool: an opposite fresh champion signal closes a
flat or losing fade (<= +2 %) and enters the trend; no other handover."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
FAMS = ["champ", "calm", "orb", "xfade"]
RULES = {"B": "flat", "B_th": 0.02}
signals = genlib.make(FAMS, RULES)
