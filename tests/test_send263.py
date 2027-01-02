"""Generated inputs and a private in-memory pipe. No live readers or workers."""
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from apex import evidence_recorder
from apex.evidence_recorder import Recorder


@pytest.mark.parametrize("sequence", [2, 2**53 - 2])
@pytest.mark.parametrize("size", [0, 1, 16_384, 65_536, 262_144, 327_680])
@pytest.mark.parametrize("anchor", [None, b"", b'{"mark":"\xe2\x82\xb9"}', b"x" * 16_384],
                         ids=["absent", "empty", "utf8", "large"])
def test_exact_wire_lines_and_single_flush(sequence, size, anchor):
    rec, proc = Recorder(Mock()), Mock()
    data = b"v" * size
    expected = [call.write(b"anchors\t" + anchor + b"\n")] if anchor else []
    expected.extend([call.write(str(sequence).encode("ascii") + b"\t" + data + b"\n"), call.flush()])
    rec._send(proc, sequence, data, anchor)
    assert proc.stdin.mock_calls == expected
    assert rec.sent == 1 and rec.sent_bytes == size + len(anchor or b"")
    assert rec.last_sent is not None and rec._pending is None
    proc.terminate.assert_not_called()


@pytest.mark.parametrize("fault", ["anchor", "state", "flush"])
@pytest.mark.parametrize("already_sent", [0, 4])
def test_pipe_failure_never_counts_a_partial_publication(fault, already_sent):
    rec, proc = Recorder(Mock()), Mock()
    proc.poll.return_value = None
    rec.sent = already_sent
    rec.accepted_bytes = 1_000_000 if already_sent else 0   # 2 Jan: more than the pipe holds, so the worker reads
    rec.last_sent = prior = 123.0 if already_sent else None
    rec.readings = Mock()
    backup = SimpleNamespace(helper=None, next_check=float("inf"), pending=b"depth")
    reader = Mock()
    reader.read.return_value = (8, b"state")
    wire = bytearray()

    def check_pending():
        assert rec._pending[0] is proc and rec.sent_bytes == 10
        assert rec.sent == already_sent and rec.last_sent == prior
        assert rec._write_limit() == (rec.WRITE_LIMIT_S if already_sent else rec.START_LIMIT_S)

    def write(line):
        check_pending()
        if fault == ("anchor" if not wire else "state"):
            wire.extend(line[:3])
            raise BrokenPipeError("partial write")
        wire.extend(line)
        return len(line)

    def flush():
        check_pending()
        raise BrokenPipeError("flush")

    proc.stdin.write.side_effect = write
    proc.stdin.flush.side_effect = flush
    with pytest.raises(BrokenPipeError):
        rec._poll(proc, reader, backup)
    assert wire == {"anchor": b"anc", "state": b"anchors\tdepth\n8\ts",
                    "flush": b"anchors\tdepth\n8\tstate\n"}[fault]
    assert proc.stdin.flush.call_count == int(fault == "flush")
    assert rec._pending is None and rec.sent == already_sent and rec.last_sent == prior
    assert backup.pending == b"depth"
    rec.readings.offer.assert_not_called()
    proc.terminate.assert_called_once_with()
    proc.wait.assert_called_once_with(timeout=2)


def test_first_slot_then_slow_flush_then_stop_before_third_read(monkeypatch):
    # A restarted observer can begin at a sequence greater than two. During
    # a slow first write the next notification must survive the previous clear.
    rec, proc, reader = Recorder(Mock()), Mock(), Mock()
    proc.poll.return_value = None
    rec._ready = Mock()
    rec._ready.is_set.return_value = False
    rec.readings = Mock()
    rec._read_sequence = 18
    backup = SimpleNamespace(helper=None, next_check=float("inf"), pending=b"depth")
    reader.read.side_effect = [(16, b"first"), (18, b"next")]
    clock = SimpleNamespace(now=0.)
    monkeypatch.setattr(evidence_recorder, "time", SimpleNamespace(
        monotonic=lambda: clock.now, time=lambda: 0.))
    waits = []

    def wait(delay):
        waits.append(delay)
        if len(waits) == 2:
            rec._ready.set.assert_called_once_with()
        if len(waits) == 3:
            rec.done.set()
        return False

    def flush():
        if rec.sent == 0:
            assert rec._read_sequence == 16
            rec.notify_state(18)
            clock.now += 2 * rec.POLL_S

    rec._ready.wait.side_effect = wait
    proc.stdin.flush.side_effect = flush
    rec._poll_while_running(proc, reader, backup)
    assert waits == [0., 0., rec.POLL_S]
    assert reader.read.call_count == 2 and rec._read_sequence == 18
    assert proc.stdin.mock_calls == [
        call.write(b"anchors\tdepth\n"), call.write(b"16\tfirst\n"), call.flush(),
        call.write(b"18\tnext\n"), call.flush()]
    assert rec.readings.offer.call_args_list == [call(b"first"), call(b"next")]
    assert rec.sent == 2 and rec._pending is None and backup.pending is None
