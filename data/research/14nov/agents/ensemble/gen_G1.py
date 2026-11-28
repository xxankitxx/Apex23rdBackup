"""ensemble scheduler, schedule G1 (frozen from specs.json; theme ensemble, 14 Nov). One generator, several simple
families, a schedule per day type: units (family, exit variant, window[, gate]) in priority order; see gen_lib.py
and fams.py. Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib

SPEC = {'normal': [('mrU', 'h30', 'all'), ('mom20_4', 'w', 'all'), ('qxf', 'def', 'all'), ('vband', 'h30', 'am'), ('pb', 'w60', 'am'), ('fade10_4', 'w60', 'all'), ('mom30_5', 'def', 'all'), ('fade20_6', 'w60', 'am')], 'expiry': [('mom5_2', 'w60', 'all')]}
signals = gen_lib.make(SPEC, tag="G1")
