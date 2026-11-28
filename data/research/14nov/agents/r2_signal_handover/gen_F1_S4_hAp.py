"""FINALIST F1 (r2_signal_handover): one position, four families on arena.pool's semantics (champion; F1 HMM calm-state
fade; orb_late; xfade), plus ONE handover rule: while a champion trade is open and IN PROFIT (bid / entry > 1 at the
decision second), an opposite fade signal sells it and buys the fade in the same second (the fade is the trend
trade's take-profit and the fade's entry). Everything else is first come, first served. Exits: each family's own."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
FAMS = ["champ", "calm", "orb", "xfade"]
RULES = {"A": "profit", "A_th": 0.0}
signals = genlib.make(FAMS, RULES)
