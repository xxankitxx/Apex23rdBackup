"""CONTROL + FINALIST in one pass: every gap of >= 0.2 day-sigmas, bought in the gap's direction at 09:20 on normal
days, tagged 'revgap' (prior close in the far 40 % of the prior range = gen_revgap, identical trades) or 'contgap'
(the rest). One signal a day, so the two tags never interact; the revgap subset IS gen_revgap."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _genbase import bars
from gen_revgap import Z, LMAX, K, ploc


def signals(ctx):
    if ctx["D"]["dte0"]:
        return []
    B = bars(ctx)
    if B is None or abs(B["g"]) < Z:
        return []
    return [(60 * K + 59, "CE" if B["g"] > 0 else "PE", "revgap" if ploc(B) <= LMAX else "contgap")]
