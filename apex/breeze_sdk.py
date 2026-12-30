"""Loads the broker's library (breeze_connect) when the broker's instrument-list download is refused.

30 Dec 2026: the library downloads SecurityMaster.zip from one fixed address while it is being imported, and again
at login. That morning the broker's file server answered that address with 403 "Access Denied", so the import
raised, the feed exited with code 1 and the supervisor restarted it in a loop. The same list, in the same layout,
is published at the broker's older address (NewSecurityMaster). `ready()` tries the library's own address first
and uses the other one only when the first fails. Call it before any `import breeze_connect`.
Nothing here reads credentials, and nothing is sent: both addresses are plain public downloads."""
import sys
import urllib.request

OTHER_URLS = ("https://directlink.icicidirect.com/NewSecurityMaster/SecurityMaster.zip",)
_state = {"done": False, "used": ""}


def _fetch_ok(opener, url, timeout=25):
    try:
        with opener(urllib.request.Request(url, headers={"Range": "bytes=0-63"}), timeout=timeout) as r:
            return r.status in (200, 206) and r.read(4)[:2] == b"PK"
    except Exception:
        return False


def ready(log=None, opener=None):
    """Make `import breeze_connect` safe. Returns the address the instrument list will come from."""
    if _state["done"] and "breeze_connect.breeze_connect" in sys.modules:
        return _state["used"]
    opener = opener or urllib.request.urlopen
    import importlib.util
    import os
    cfg = sys.modules.get("config")
    if cfg is None or not hasattr(cfg, "SECURITY_MASTER_URL"):
        # The library reads its settings with a bare `import config` from its own folder. Load that file alone
        # under the same name first: importing the package itself would start the download.
        try:
            spec = importlib.util.find_spec("breeze_connect")      # finds the folder, imports nothing
        except ValueError:                                         # already loaded and without a file of its own (a
            return ""                                              # stand-in in a test): there is nothing to look up
        if spec is None or not spec.submodule_search_locations:
            return ""
        path = os.path.join(list(spec.submodule_search_locations)[0], "config.py")
        if "config" in sys.modules or not os.path.isfile(path):   # another `config` is loaded: leave it alone
            return ""
        s = importlib.util.spec_from_file_location("config", path)
        cfg = importlib.util.module_from_spec(s)
        s.loader.exec_module(cfg)
        sys.modules["config"] = cfg
    own = cfg.SECURITY_MASTER_URL
    used = own
    if not _fetch_ok(opener, own):
        for u in OTHER_URLS:
            if u != own and _fetch_ok(opener, u):
                used = u
                cfg.SECURITY_MASTER_URL = u
                if log:
                    log("broker refused its instrument list at the usual address; using its other address "
                        "(NewSecurityMaster) for this run")
                break
        else:
            if log:
                log("broker's instrument list cannot be downloaded from either address; login will fail until it can")
    _state.update(done=True, used=used)
    return used
