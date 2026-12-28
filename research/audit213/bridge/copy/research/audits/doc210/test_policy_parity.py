"""Truth-table comparison with the original pure entry predicates only."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from research.audits.doc210.rules import PROFILES, decide


def original_predicates():
    # Load by path because the study scripts use sibling imports. Restore the
    # interpreter's import table before running any checks. No data readers run.
    home = Path(__file__).resolve().parents[1]
    with patch.dict(sys.modules):
        for folder, name in (("doc203", "frames"), ("doc203", "pricing"),
                             ("doc205", "shadow_policies")):
            spec = spec_from_file_location(name, home / folder / (name + ".py"))
            module = module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
        return module.decisions


class PolicyParity(unittest.TestCase):
    def test_original_boolean_decisions(self):
        previous = original_predicates()
        cases = 0
        trends = (("BREAKOUT", 1), ("DIRECTIONAL", -1), ("RANGE", 1), (None, None))
        for side, rr in ((1, "CE"), (-1, "PE")):
            key = "NIFTY|OPT|2030-01-01|25000|" + rr
            for fut in product((99., 100., 101.), repeat=3):
                for quotes in product(((8., 9.), (9., 10.), (10., 11.)), repeat=3):
                    fields = {}
                    for i, (px, (bid, ask)) in enumerate(zip(fut, quotes)):
                        t = (100 + i * 30) * 10**9
                        fields[t, key] = (t, key, t, [bid, bid, 65, ask, 65], t, [], None, [t, px])
                    for state, direction in trends:
                        data = dict(key=key, rr=rr, trigger_t=160.,
                                    signal_trig=dict(regime=state, regime_dir=direction))
                        old = previous(data, fields)
                        for rule in set(PROFILES.values()):
                            outcome = decide(rule, side, fut, quotes, state, direction)
                            self.assertEqual(outcome == "veto", old[rule],
                                             (rule, side, fut, quotes, state, direction))
                            cases += 1
        self.assertEqual(cases, 17496)
