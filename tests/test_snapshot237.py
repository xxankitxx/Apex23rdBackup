"""Only generated local snapshots. No worker, server, broker or shared mapping."""
from types import SimpleNamespace

import pytest

from tests.test171_ipc import definitions


@pytest.mark.parametrize("platform, nbytes, reported, stale, expected, want_read", [
    ("nt", 90_945, 90_945, False, 200, 90_946),
    ("nt", 1_500_000, 1_500_000, False, 200, 1_500_001),
    ("nt", 1_500_001, 1_500_001, False, 503, None),
    ("nt", 5, 6, False, 503, 7),              # short
    ("nt", 7, 6, False, 503, 7),              # grew
    ("nt", 0, 0, False, 503, None),
    ("nt", 20, 20, True, 503, None),
    ("posix", 20, 20, False, 200, 1_500_001),
])
def test_windows_snapshot_uses_one_bounded_read_and_releases_before_response(
        tmp_path, monkeypatch, platform, nbytes, reported, stale, expected, want_read):
    payload = b"x" * nbytes
    path = tmp_path / "current.json"
    path.write_bytes(payload)
    staged = tmp_path / "snapshot.tmp"
    staged.write_bytes(b"next")
    observer = SimpleNamespace(directory=lambda: tmp_path, status="running", started_ns=1)
    calls, reads = [], []
    real_open = type(path).open

    def opened(self, mode, *, buffering):
        assert self == path and mode == "rb"
        assert buffering == (0 if platform == "nt" else -1)
        handle = real_open(self, mode, buffering=buffering)
        read = handle.read

        def count(n):
            reads.append(n)
            return read(n)

        handle.read = count
        calls.append(handle)
        return handle

    def stat(fd):
        assert calls[-1].fileno() == fd
        return SimpleNamespace(st_size=reported, st_mtime_ns=0 if stale else 1)

    def respond(body=None, **options):
        assert len(calls) == 1 and calls[0].closed
        staged.replace(path)  # worker can place the next snapshot immediately
        return body, options

    gateway = definitions("gateway.py", {"evidence", "GATEWAY_BUILD"}, OBSERVER=observer,
                          Response=respond, os=SimpleNamespace(name=platform, fstat=stat))
    with monkeypatch.context() as m:
        m.setattr(type(path), "open", opened)
        body, options = gateway.evidence()
    assert reads == ([] if want_read is None else [want_read])
    assert options.get("status_code", 200) == expected
    assert body == (payload if expected == 200 else None)
    assert path.read_bytes() == b"next"
