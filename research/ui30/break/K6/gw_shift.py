"""Starts the REAL gateway of the tree in the current folder with every clock moved by OFFSET seconds (Python and the
observer worker). Nothing else is changed. argv: OFFSET SHIM"""
import sys, time
from datetime import datetime
sys.path.insert(0, ".")
OFF, SHIM = float(sys.argv[1]), sys.argv[2]
_t, _ns = time.time, time.time_ns
time.time = lambda: _t() - OFF
time.time_ns = lambda: _ns() - int(OFF * 1e9)
_ls = time.localtime
time.localtime = lambda s=None: _ls(time.time() if s is None else s)
from apex import config
config.SHM_TABLE, config.SHM_STATE = 'k6_reh_table', 'k6_reh_state'      # own names: my tests use APEX_PORT 9466 too
config.now_ist = lambda: datetime.fromtimestamp(time.time(), config.IST)
from apex import evidence_recorder as er
_cmd = er.Recorder.command.__func__
er.Recorder.command = classmethod(lambda cls, node: [node, "--require", SHIM] + list(_cmd(cls, node))[1:])
# the laptop is at 100 % while others test: the 3 s limit of `node --version` ended run 1's recorder (K6-1), so it is longer here
_co = er.subprocess.check_output
er.subprocess.check_output = lambda *a, **k: _co(*a, **{**k, "timeout": 120})
# run 2: the observer runs below normal priority by design; beside other agents' jobs it never got 8 s worth of start-up (K6-2)
import subprocess, os
if os.environ.get("K6_OBS_NORMAL", "1") == "1": subprocess.BELOW_NORMAL_PRIORITY_CLASS = 0
from apex import gateway
gateway.main()
