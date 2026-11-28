"""FINALIST F2 (r2_signal_handover): F1 plus rule B, the theme's full handover: while a fade is open and flat or losing
(bid / entry - 1 <= +2 % at the decision second), an opposite fresh champion signal sells it and buys the trend."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
FAMS = ["champ", "calm", "orb", "xfade"]
RULES = {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02}
signals = genlib.make(FAMS, RULES)
