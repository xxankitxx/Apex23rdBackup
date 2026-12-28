"""Audit 213 (worker): log every file the process opens for writing, and reads under data/, logs/, secrets/.
Active only when AUDIT213_LOG is set. Names only, never contents. Installed through PYTHONPATH."""
import os
import sys

_base = os.environ.get("AUDIT213_LOG")
if _base:
    _f = open(f"{_base}.{os.getpid()}.txt", "a", buffering=1, encoding="utf-8")
    _f.write(f"start\t{sys.executable}\t{os.getpid()}\n")
    _W = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
    _ROOT = r"d:\apexoptions"
    _EVENTS = {"os.mkdir", "os.rename", "os.remove", "os.rmdir", "os.truncate", "os.utime", "os.chmod",
               "os.link", "os.symlink", "shutil.copyfile", "shutil.copymode", "shutil.copystat",
               "shutil.copytree", "shutil.move", "shutil.rmtree", "sqlite3.connect", "subprocess.Popen",
               "os.system", "os.startfile", "socket.bind", "socket.connect", "mmap.__new__",
               "_winapi.CreateFile", "_winapi.CreateNamedPipe", "_winapi.CreateProcess",
               "tempfile.mkstemp", "tempfile.mkdtemp", "winreg.CreateKey", "winreg.SetValue",
               "socket.sendto", "http.client.connect", "urllib.Request", "os.spawn", "os.exec",
               "winsound.PlaySound"}

    def _hook(event, args):
        try:
            if event == "open":
                path, mode, flags = args
                wr = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
                     (isinstance(flags, int) and flags & _W)
                p = str(path)
                low = os.path.abspath(p).lower() if isinstance(path, (str, bytes, os.PathLike)) else p
                if wr:
                    _f.write(f"WRITE\t{low}\t{mode}\t{flags}\n")
                elif low.startswith(_ROOT + "\\data") or low.startswith(_ROOT + "\\logs") \
                        or low.startswith(_ROOT + "\\secrets") or low.endswith("day_levels.json"):
                    _f.write(f"read\t{low}\n")
            elif event in _EVENTS:
                _f.write(f"{event}\t{args!r}\n")
        except Exception as exc:          # the hook must never break the process it watches
            try:
                _f.write(f"hook-error\t{event}\t{type(exc).__name__}\n")
            except Exception:
                pass

    sys.addaudithook(_hook)
    try:
        import _winapi
        for _n in ("CreateFileMapping", "OpenFileMapping"):
            _o = getattr(_winapi, _n)

            def _w(*a, _o=_o, _n=_n):
                _f.write(f"{_n}\t{a!r}\n")
                return _o(*a)
            setattr(_winapi, _n, _w)
    except Exception as exc:
        _f.write(f"winapi-wrap-failed\t{type(exc).__name__}\n")
