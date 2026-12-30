"""30 Dec 2026: the broker refused the library's download address (403) and the feed crash-looped. No network here."""
import importlib
import io
import sys
import types
import urllib.error

import pytest

from apex import breeze_sdk

OWN = "https://example.invalid/MotherAppMaster/SecurityMaster.zip"


class _Resp(io.BytesIO):
    status = 206

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def _opener(good):
    seen = []

    def op(req, timeout=None):
        seen.append(req.full_url)
        if req.full_url in good:
            return _Resp(b"PK\x03\x04")
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", None, None)
    op.seen = seen
    return op


@pytest.fixture
def cfg(monkeypatch):
    m = types.ModuleType("config")
    m.SECURITY_MASTER_URL = OWN
    monkeypatch.setitem(sys.modules, "config", m)
    monkeypatch.setitem(breeze_sdk._state, "done", False)
    return m


def test_the_usual_address_is_kept_when_it_answers(cfg):
    said = []
    assert breeze_sdk.ready(said.append, _opener({OWN})) == OWN
    assert cfg.SECURITY_MASTER_URL == OWN and said == []


def test_a_refused_address_falls_back_to_the_other_one_and_says_so(cfg):
    said = []
    op = _opener(set(breeze_sdk.OTHER_URLS))
    assert breeze_sdk.ready(said.append, op) == breeze_sdk.OTHER_URLS[0]
    assert cfg.SECURITY_MASTER_URL == breeze_sdk.OTHER_URLS[0] and op.seen[0] == OWN
    assert len(said) == 1 and "other address" in said[0]


def test_both_refused_leaves_the_setting_alone_and_says_so(cfg):
    said = []
    assert breeze_sdk.ready(said.append, _opener(set())) == OWN
    assert cfg.SECURITY_MASTER_URL == OWN and "cannot be downloaded" in said[0]


def test_every_place_that_loads_the_library_calls_ready_first():
    import pathlib
    root = pathlib.Path(breeze_sdk.__file__).resolve().parents[1]
    for rel, n in (("apex/feed_breeze.py", 2), ("apex/breadth_live.py", 1), ("run_apex.py", 1)):
        s = (root / rel).read_text(encoding="utf-8")
        assert s.count("breeze_sdk.ready(") >= n, rel
        first_import = min(i for i in (s.find("from breeze_connect import"), s.find("import breeze_connect")) if i >= 0)
        assert s.find("breeze_sdk.ready(") < first_import, rel
