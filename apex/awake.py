"""Keep the laptop out of standby while a live session runs (23 Dec 2026, docs/187 section G).

Windows on this machine enters Modern Standby after 10 idle minutes on mains. Its own log shows that during market hours
on at least six sessions in November (27 Nov 13:24 to 14:28, for one); the engine then did about a third fewer steps a minute.
The request below is Windows' ordinary "a video is playing" request: it belongs to the calling thread, changes no
setting, and ends with release() or with the process. A closed lid or the Sleep button still sleeps.
"""
import sys

_CONTINUOUS, _SYSTEM, _DISPLAY = 0x80000000, 0x00000001, 0x00000002


def _call(flags, api=None):
    try:
        if api is None:
            if sys.platform != "win32":
                return False
            import ctypes
            api = ctypes.windll.kernel32.SetThreadExecutionState
            api.argtypes, api.restype = [ctypes.c_uint], ctypes.c_uint
        return bool(api(flags))
    except Exception:           # never a reason for a session not to start or stop
        return False


def hold(api=None):
    """Ask Windows not to idle into standby. True when accepted. Call from the thread that lives as long as the session."""
    return _call(_CONTINUOUS | _SYSTEM | _DISPLAY, api)


def release(api=None):
    return _call(_CONTINUOUS, api)
