"""Verifier stand-in (audit 213, launcher_v). NOT the real worker: it only sleeps, so the process list holds a
process with the real worker's command line shape. Opens nothing, writes nothing."""
import time
time.sleep(22)
