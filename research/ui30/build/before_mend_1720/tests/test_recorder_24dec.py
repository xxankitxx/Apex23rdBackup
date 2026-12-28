"""The minute lines hang off the recorder, after the observer has its publication (23 Dec). No worker is started."""
from types import SimpleNamespace
from unittest.mock import Mock

from apex import evidence_recorder as er


def rig(monkeypatch, offer):
    made = []

    class Lines:
        def __init__(self, folder=None, suffix="", out=None, log=None):
            made.append((folder, suffix, log))

        def offer(self, data):
            return offer(data)

    monkeypatch.setattr("apex.readings_log.ReadingsLog", Lines)
    log = Mock()
    rec = er.Recorder(log)
    backup = SimpleNamespace(helper=None, pending=None, next_check=float("inf"))
    return rec, backup, made, log


def test_each_publication_is_offered_once_after_the_observer_has_it(monkeypatch):
    order = []
    rec, backup, made, log = rig(monkeypatch, lambda data: order.append(("line", data)))
    monkeypatch.setattr(rec, "_send", lambda proc, seq, data, extra: order.append(("sent", data)))
    feed = iter([(2, b"a"), (2, None), (4, b"b"), (6, b"c")])
    reader = SimpleNamespace(read=lambda: next(feed))
    rec._poll(object(), reader, backup)
    rec._poll(object(), reader, backup)
    rec._poll(object(), reader, backup)
    rec._poll(object(), reader, backup)         # another worker after a restart: the same minute log
    assert order == [("sent", b"a"), ("line", b"a"), ("sent", b"b"), ("line", b"b"), ("sent", b"c"), ("line", b"c")]
    assert made == [(rec.public_dir(), rec.suffix(), log)]


def test_a_fault_in_the_minute_lines_cannot_reach_the_send_path(monkeypatch):
    def broken(data):
        raise RuntimeError("no")
    rec, backup, made, log = rig(monkeypatch, broken)
    sent = []
    monkeypatch.setattr(rec, "_send", lambda proc, seq, data, extra: sent.append((data, extra)))
    backup.pending = b"x"
    for i in range(3):
        rec._poll(object(), SimpleNamespace(read=lambda: (2, b"a")), backup)
    assert sent == [(b"a", b"x"), (b"a", None), (b"a", None)] and backup.pending is None
    log.assert_called_once_with("readings", "minute lines stopped: RuntimeError")


def test_a_failed_send_is_not_offered(monkeypatch):
    offered = []
    rec, backup, made, log = rig(monkeypatch, offered.append)

    def fail(*a):
        raise OSError
    monkeypatch.setattr(rec, "_send", fail)
    try:
        rec._poll(object(), SimpleNamespace(read=lambda: (2, b"a")), backup)
    except OSError:
        pass
    assert offered == [] and made == []
