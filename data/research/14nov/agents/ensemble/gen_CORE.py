"""ensemble scheduler, schedule CORE (frozen from specs.json; theme ensemble, 14 Nov). One generator, several simple
families, a schedule per day type: units (family, exit variant, window[, gate]) in priority order; see gen_lib.py
and fams.py. Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib

SPEC = {'normal': [('mrU', 'h30', 'all'), ('mom20_4', 'w', 'all'), ('qxf', 'def', 'all'), ('vband', 'h30', 'am')], 'expiry': [('mom10_3', 'w', 'all')]}
signals = gen_lib.make(SPEC, tag="CORE")
