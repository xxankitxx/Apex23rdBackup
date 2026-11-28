"""ensemble scheduler, schedule G3 (frozen from specs.json; theme ensemble, 14 Nov). One generator, several simple
families, a schedule per day type: units (family, exit variant, window[, gate]) in priority order; see gen_lib.py
and fams.py. Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib

SPEC = {'normal': [('mom20_4', 'w', 'all'), ('orbf30', 'w', 'all'), ('pb', 'w', 'am'), ('fade10_4', 'w60', 'all'), ('fade60_5', 'def', 'am')], 'expiry': [('mom5_2', 'w60', 'all')]}
signals = gen_lib.make(SPEC, tag="G3")
