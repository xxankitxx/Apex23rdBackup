"""StateBlob interleaving tests. All reads and writes use local buffers."""
from types import SimpleNamespace

import pytest

from apex.table import StateBlob


class Buffer(bytearray):
    interrupt = False
    after_copy = None

    def __setitem__(self, key, value):
        # Observe every payload write, including the first one after a failure.
        assert StateBlob.HDR.unpack_from(self)[0] & 1
        if self.interrupt:
            super().__setitem__(slice(key.start, key.start + 2), value[:2])
            raise InterruptedError("partial payload")
        super().__setitem__(key, value)

    def __getitem__(self, key):
        result = super().__getitem__(key)
        if self.after_copy is not None:
            callback, self.after_copy = self.after_copy, None
            callback()
        return result


def _attach(buf):
    blob = StateBlob.__new__(StateBlob)
    blob.shm = SimpleNamespace(buf=buf)
    blob._seq = 0
    return blob


@pytest.mark.parametrize("publish", [StateBlob.write_state, StateBlob.write])
def test_recovery_from_partial_writes(publish):
    buf = Buffer(4096)
    writer, gateway, observer = (_attach(buf) for _ in range(3))
    publish(writer, {"frame": 1})
    assert gateway.read() == (2, b'{"frame":1}')
    buf.interrupt = True
    for _ in range(2):
        with pytest.raises(InterruptedError):
            publish(writer, {"partial": 22})
        assert StateBlob.HDR.unpack_from(buf) == (3, 0)
        assert gateway.read() == observer.read() == (3, None)
    buf.interrupt = False
    publish(_attach(buf), {"frame": 4})
    assert gateway.read() == observer.read() == (4, b'{"frame":4}')
    assert gateway.read() == (4, None)
    publish(writer, {"frame": 5})
    assert gateway.read() == (6, b'{"frame":5}')


def test_changed_sequence_during_copy_and_skipped_frames():
    buf = Buffer(4096)
    writer, gateway, observer = (_attach(buf) for _ in range(3))
    writer.write_state({"frame": 1})
    buf.after_copy = lambda: writer.write_state({"frame": 22})
    assert gateway.read() == (2, None)
    assert gateway._seq == 0
    assert gateway.read() == (4, b'{"frame":22}')
    writer.write_state({"frame": 3})
    writer.write_state({"frame": 4})
    assert gateway.read() == observer.read() == (8, b'{"frame":4}')


def test_oversize_preserves_interrupted_header_and_high_sequence_bits(monkeypatch):
    from apex import table

    # The sequence starts at offset 0 and the length at offset 8.
    buf = memoryview(bytearray(128))
    seq = (1 << 61) + 1
    buf[:12] = seq.to_bytes(8, "little") + b"\x00" * 4
    writer, gateway = _attach(buf), _attach(buf)
    monkeypatch.setattr(table.config, "STATE_BYTES", len(buf))
    original = bytes(buf)
    writer.write_state({"oversize": "x" * len(buf)})
    assert bytes(buf) == original
    assert gateway.read() == (seq, None)
    writer.write_state({"ok": 1})
    assert bytes(buf[:12]) == (seq + 1).to_bytes(8, "little") + (8).to_bytes(4, "little")
    assert gateway.read() == (seq + 1, b'{"ok":1}')
