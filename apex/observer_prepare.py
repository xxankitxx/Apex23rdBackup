"""Optional local Node compilation for an installed Windows observer.

Run as a module after a code update. The child receives immediate EOF in an
empty directory. It cannot write to any of the real observation journals.
The recorder only uses successfully prepared builds of this same binary.
"""
import os
from pathlib import Path


_IMAGE_FLAGS = ["--no-lazy", "--max-old-space-size=96", "--max-semi-space-size=16"]
_BUILTINS = "for(const k of ['fs','path','url','net','crypto'])require(k);"


def _image_hash(path):
    import hashlib
    if path.is_symlink() or not 0 < path.stat().st_size <= 32 * 1024 * 1024:
        return None
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def _prepare_image(folder, node, script, env, identity, flags):
    """Prepare only Node built-ins. No app code, app settings or papers in the builder."""
    import json
    import subprocess
    import tempfile
    if not identity or ["--no-lazy", *flags] != _IMAGE_FLAGS:
        return 0
    with tempfile.TemporaryDirectory(dir=folder, prefix="prepare-") as tmp:
        blob = Path(tmp) / 'builtins.blob'
        builder = Path(tmp) / 'init.cjs'
        builder.write_bytes(_BUILTINS.encode('ascii'))
        opt = "--snapshot-blob=" + str(blob)
        base = [node, *_IMAGE_FLAGS]
        options = dict(cwd=tmp, input=b'', capture_output=True, check=True, timeout=30,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        clean = {k:env[k] for k in ("SystemRoot", "WINDIR") if k in env}
        built = subprocess.run([*base, '--build-snapshot', opt, str(builder)], env=clean, **options)
        digest = _image_hash(blob)
        if built.stdout or built.stderr or not digest:
            return 0
        # Check the real entry point in a different, entirely empty directory.
        with tempfile.TemporaryDirectory(prefix="apex-builtin-test-") as test:
            check = subprocess.run([*base, opt, str(script), test, test],
                env=dict(env, NODE_COMPILE_CACHE=str(folder / 'bytecode')), **dict(options,cwd=test))
            if (check.stdout or b'input closed by the gateway after 0 publications' not in check.stderr
                    or b'unavailable' in check.stderr or b'uncaught' in check.stderr
                    or (Path(test)/'current.json').exists() or identity != _identity(node)):
                return 0
        size = blob.stat().st_size
        meta = Path(tmp) / 'image.json'
        meta.write_text(json.dumps([identity, _IMAGE_FLAGS, digest]), encoding='ascii')
        # The marker is last. A partial refresh fails validation on the normal path.
        os.replace(blob, folder / "builtins.blob")
        os.replace(meta, folder / "image.json")
        return size


def _pin(blob):
    """Deny competing writes/deletes through the child open on Windows."""
    import ctypes as c
    import msvcrt
    from ctypes import wintypes as w
    create = c.WinDLL('kernel32', use_last_error=True).CreateFileW
    create.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,w.DWORD,w.HANDLE]
    create.restype = w.HANDLE
    handle = create(str(blob),0x80000000,1,None,3,0,None)  # read, share read, open existing
    if handle == w.HANDLE(-1).value:
        raise c.WinError(c.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY | os.O_NOINHERIT)
    except BaseException:
        c.WinDLL('kernel32').CloseHandle(w.HANDLE(handle))
        raise
    try:
        return os.fdopen(fd, 'rb')
    except BaseException:
        os.close(fd)
        raise


def launch(script, command, env, *, first=True, hold=None):
    """Check optional prepared data before the first worker, outside the input loop."""
    args, child = apply(script, command, env)
    if not first or hold is None or args is command:
        return args, child
    import json
    try:
        flags = args[1:args.index(str(script))]
        # Permit an observer test preload, but no additional engine flags.
        while len(flags) >= 3 and flags[1] in ("-r","--require"):
            flags = [flags[0], *flags[3:]]
        if flags != _IMAGE_FLAGS:
            return args, child
        folder = Path(child['NODE_COMPILE_CACHE']).parent
        with (folder/'image.json').open('rb') as f:
            info = f.read(2049)
        if len(info) > 2048:
            return args, child
        identity, expected, digest = json.loads(info)
        blob = folder/'builtins.blob'
        if (expected == flags and _matches(identity,args[0])
                and isinstance(digest, str) and len(digest)==64):
            from contextlib import ExitStack
            with ExitStack() as pending:
                pending.enter_context(_pin(blob))
                if digest == _image_hash(blob):
                    hold.callback(pending.pop_all().close)
                    return [*args[:2], '--snapshot-blob='+str(blob), *args[2:]], child
    except (AttributeError, OSError, ValueError, TypeError, RecursionError):
        pass
    return args, child


def _wide_windows_host():
    """Only reuse a multi-CPU probe on an unrestricted single-group host."""
    if os.name != "nt":
        return None
    import ctypes as c
    from ctypes import wintypes as w
    dll = c.WinDLL("kernel32", use_last_error=True)
    # Process pseudo-handle. No handle to open or close, no priority edits.
    current = w.HANDLE(-1)
    system, allowed = c.c_size_t(), c.c_size_t()
    if (dll.GetActiveProcessorGroupCount() != 1 or
            not dll.GetProcessAffinityMask(current, c.byref(allowed), c.byref(system))
            or allowed.value != system.value or allowed.value.bit_count() < 2):
        return None
    job = w.BOOL()
    if not dll.IsProcessInJob(current, None, c.byref(job)):
        return None
    if job.value:
        rate = (w.DWORD * 2)()  # JobObjectCpuRateControlInformation
        if not dll.QueryInformationJobObject(None, 15, c.byref(rate), c.sizeof(rate), None) or rate[0]:
            return None
    return allowed.value


def _identity(node):
    mask = _wide_windows_host()
    if not mask:
        return None
    info = os.stat(node)
    if not info.st_ino:
        return None
    return [node, info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, mask]


def _matches(identity, node):
    return (type(identity) is list and len(identity)==6 and type(identity[0]) is str
            and all(type(x) is int for x in identity[1:]) and identity == _identity(node))


def _supported(version, minimum):
    if not isinstance(version, str) or not version.startswith('v'):
        return False
    parts = version[1:].split('.')
    return (len(parts) == 3 and all(x.isascii() and x.isdecimal() and len(x)<=5 for x in parts)
            and int(parts[0]) >= minimum)


def _save_probe(folder, node, env, original):
    """Record a successful offline probe, never a command or executable code."""
    import json
    import subprocess
    import tempfile
    if not original:
        return False
    data = subprocess.check_output(
        [node, "--single-threaded", "-p", "process.version+' '+require('node:os').availableParallelism()"],
        env=env, text=True, timeout=15, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW)
    version, _, count = data.strip().partition(" ")
    from .evidence_recorder import Recorder
    if (not _supported(version, Recorder.MIN_NODE) or count != str(original[-1].bit_count())
            or _identity(node) != original):
        return False
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as test:
        tmp = Path(test.name)
        test.write(json.dumps([original, version]).encode())
    try:
        os.replace(tmp, folder / "node-check.json")
    finally:
        tmp.unlink(missing_ok=True)
    return True


def prepared_version(script, node, env, minimum):
    """A miss or ambiguity always means running the normal child probe."""
    import json
    try:
        folder = location(script, node, env)
        if not folder or not (folder / "ready").is_file() or not (folder / "bytecode").is_dir():
            return None
        with (folder / "node-check.json").open("rb") as f:
            data = f.read(2049)
        if len(data) > 2048:
            return None
        identity, version = json.loads(data)
        if _supported(version, minimum) and _matches(identity,node):
            return version
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        pass
    return None


def location(script, node, env):
    base = os.environ.get("LOCALAPPDATA")
    build = env.get("APEX_GATEWAY_BUILD_ID", "")
    if (os.name != "nt" or not base or not os.path.isabs(base)
            or os.environ.get("NODE_DISABLE_COMPILE_CACHE") == "1"
            or not env.get("APEX_SR_PAPER") or not os.path.isabs(node)
            or len(build) != 8 or any(c not in "0123456789abcdef" for c in build)):
        return None
    import hashlib
    info = os.stat(node)
    key = repr((str(script), node, info.st_size, info.st_mtime_ns, build))
    name = hashlib.sha256(key.encode("utf8")).hexdigest()[:24]
    return Path(base) / "ApexOptions" / "observer-compile" / name


def apply(script, command, env):
    """Fail open to the original launcher on a miss or incomplete directory."""
    if not env or str(script) not in command or "--single-threaded" in command:
        return command, env
    try:
        folder = location(script, command[0], env)
        if folder and (folder / "ready").is_file():
            data = folder / "bytecode"
            # Opening the directory also checks that it exists. Windows
            # supplies file types with the listing, so stop at the first
            # version directory without a second path lookup per entry.
            with os.scandir(data) as entries:
                if any(entry.is_dir() for entry in entries):
                    return ([command[0], "--no-lazy", *command[1:]],
                            dict(env, NODE_COMPILE_CACHE=str(data)))
    except (OSError, TypeError, ValueError):
        pass
    return command, env


def prepare(script, command, env):
    """Offline only. Never called by the feed, gateway or normal launcher."""
    import subprocess
    import tempfile
    import time

    node = command[0]
    folder = location(script, node, env)
    if not folder or "--single-threaded" in command:
        raise RuntimeError("Prepared compilation unavailable on this configuration")
    data = folder / "bytecode"
    data.mkdir(parents=True, exist_ok=True)
    # Never let a failed refresh fall back to a stale success receipt.
    for marker in ("ready", "node-check.json", "image.json"):
        (folder / marker).unlink(missing_ok=True)
    try:
        original = _identity(node)
    except (AttributeError, OSError, ValueError):
        original = None
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='observer-prepare-') as tmp:
        # No preload, clock override, script or other argument from the caller.
        flags = [s for s in command[1:command.index(str(script))]
                 if s.startswith(("--max-old-space-size=", "--max-semi-space-size="))]
        argv = [node, "--no-lazy", *flags, str(script), tmp, tmp]
        result = subprocess.run(argv, cwd=tmp, input=b"", capture_output=True, check=True,
                                timeout=30, creationflags=subprocess.CREATE_NO_WINDOW,
                                env=dict(env, NODE_COMPILE_CACHE=str(data)))
        if (b'input closed by the gateway after 0 publications' not in result.stderr
                or b'unavailable' in result.stderr or b'uncaught' in result.stderr
                or (Path(tmp) / 'current.json').exists()):
            raise RuntimeError("Empty observer did not initialize cleanly")
    count = sum(1 for f in data.rglob("*") if f.is_file() and f.stat().st_size)
    if count < 16:
        raise RuntimeError("Runtime did not populate the code cache")
    (folder / "ready").touch()
    try:
        probed = _save_probe(folder, node, env, original)
    except (AttributeError, OSError, ValueError, subprocess.SubprocessError):
        probed = False
    try:
        size = _prepare_image(folder, node, script, env, original, flags) if probed else 0
    except (AttributeError, OSError, ValueError, subprocess.SubprocessError):
        size = 0
    return {"build": env["APEX_GATEWAY_BUILD_ID"], "files": count,
            "verifiedRuntime": probed, "builtinBytes": size,
            "ms": round(1000*(time.perf_counter()-start), 2)}


if __name__ == "__main__":
    import json
    from .evidence_recorder import Recorder
    executable, why = Recorder.runtime()
    if not executable:
        raise SystemExit(why)
    print(json.dumps(prepare(Recorder.SCRIPT, Recorder.command(executable), Recorder.observer_env("260"))))
