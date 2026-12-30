"""One line in the RUNNING engine's log, from a module that must not import the engine (30 Dec 2026).

The engine runs as `python -m apex.engine_main`, so its module is `__main__`. `from ...engine_main import log` inside a
book made Python load a SECOND copy of that file, whose log file was never opened: the line went to the console and
was dropped from data/logs/engine.log without an error. The memory-break book's daily notes were lost that way from
17 Dec, and so were the council's own warnings. This finds the module that is really running, and never loads one."""
import sys


def running():
    """The engine module in use: `__main__` when the engine is the program, else apex.engine_main if a test or a
    replay has imported it, else None."""
    m = sys.modules.get("__main__")
    if str(getattr(m, "__file__", "") or "").replace("\\", "/").endswith("apex/engine_main.py") and hasattr(m, "log"):
        return m
    return sys.modules.get("apex.engine_main")


def say(msg):
    m = running()
    if m is None:
        return False
    try:
        m.log(msg)
        return True
    except Exception:
        return False
