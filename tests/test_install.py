"""First-run checks. Use temporary profiles and never contact the broker."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import run_apex
from apex import config, feed_breeze, interlock


@pytest.mark.parametrize("folder,lib", [(".venv", "Lib"), ("venv", "lib/python3.13")])
def test_scan_only_omits_installed_packages_of_a_virtualenv(tmp_path, folder, lib):
    env = tmp_path / folder
    packages = env / lib / "site-packages"
    packages.mkdir(parents=True)
    sample = "api" + "_secret=" + "abcdefgh1234"
    (packages / "library.py").write_text(sample)
    (env / ".env").write_text(sample)
    (tmp_path / "app.py").write_text(sample)
    assert len(run_apex.scan_credentials(tmp_path)) == 3
    (env / "pyvenv.cfg").write_text("include-system-site-packages = false")
    assert set(run_apex.scan_credentials(tmp_path)) == {folder + "/.env", "app.py"}


def test_install_dashboard_assets(tmp_path):
    assert not run_apex.missing_dashboard_files(config.STATIC_DIR)
    (tmp_path / "index.html").write_text(
        '<link href="/static/theme.css?v=42"><script src="/static/app.js"></script>'
        '<script src="/static/held.js" onerror="this.remove()"></script>')
    (tmp_path / "app.js").touch()
    # 22 Dec: a required file that is not linked, is absent or is empty is reported too
    need = run_apex.DASHBOARD_ASSETS | {"theme.css", "insight-research.js", "sr-paper.js", "sr-level-books.js", "premium-lab.js",
                                       "discovery234.js", "execution234.js", "forward234.js"}
    assert run_apex.missing_dashboard_files(tmp_path) == sorted("/static/" + n for n in need)
    links = "".join(f'<script src="/static/{n}"></script>' for n in sorted(run_apex.DASHBOARD_ASSETS))
    (tmp_path / "index.html").write_text('<link href="/static/theme.css?v=42">' + links)
    for n in need - {"theme.css"}:
        (tmp_path / n).write_text("x")
    assert run_apex.missing_dashboard_files(tmp_path) == ["/static/theme.css"]


@pytest.mark.parametrize("bad", ["{bad json", "[]", "null"])
def test_broken_profile_stays_intact(tmp_path, monkeypatch, bad):
    monkeypatch.setattr(config, "SECRETS_DIR", str(tmp_path))
    path = tmp_path / "breeze.json"
    path.write_text(bad)
    for func in (run_apex.cmd_session, feed_breeze.load_credentials):
        with pytest.raises(SystemExit, match="Cannot read"):
            func("")
    assert path.read_text() == bad


def test_session_recovers_missing_secret_without_overwriting_on_blank(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SECRETS_DIR", str(tmp_path))
    path = tmp_path / "breeze_friend.json"
    path.write_text(json.dumps({"api_key": "dummy", "api_secret": " "}), encoding="utf-8-sig")
    before = path.read_bytes()
    monkeypatch.setattr(run_apex.webbrowser, "open", lambda url: True)
    answers = iter([" ", "secret", "fresh"])
    monkeypatch.setattr(run_apex.getpass, "getpass", lambda prompt: next(answers))
    with pytest.raises(SystemExit, match="Empty API secret"):
        run_apex.cmd_session("friend")
    assert path.read_bytes() == before
    run_apex.cmd_session("friend")
    assert feed_breeze.load_credentials("friend") == dict(api_key="dummy", api_secret="secret", session_token="fresh")


def test_check_is_offline_and_cannot_produce_a_go(monkeypatch, capsys):
    def unexpected(*args, **kwargs):
        pytest.fail("offline check attempted network, credential access or startup")

    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    monkeypatch.setattr(run_apex, "summit_preflight", lambda day: None)
    monkeypatch.setattr(run_apex, "summit_preflight_shape", lambda day: None)   # 23 Dec: the pair-shape check reads the same saved state
    monkeypatch.setattr(run_apex, "scan_credentials", lambda root: [])
    monkeypatch.setattr(run_apex.socket, "create_connection", unexpected)
    monkeypatch.setattr(run_apex, "supervise", unexpected)
    monkeypatch.setattr(feed_breeze, "load_credentials", unexpected)
    assert run_apex.cmd_preflight("", offline=True)
    out = capsys.readouterr().out
    assert "Installation OK" in out and "GO" not in out
    monkeypatch.setattr(run_apex, "missing_dashboard_files", lambda folder: ["app.js"])
    assert not run_apex.cmd_preflight("", offline=True)


def test_preflight_network_failure_restores_timeout_and_stops(monkeypatch, capsys):
    previous = run_apex.socket.getdefaulttimeout()
    calls = []

    def login(**kwargs):
        calls.append(run_apex.socket.getdefaulttimeout())
        raise TimeoutError("private broker response")

    def disconnected(*args, **kwargs):
        raise OSError("offline")

    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", False)
    monkeypatch.setattr(run_apex, "scan_credentials", lambda root: [])
    monkeypatch.setattr(run_apex, "port_busy", lambda port: False)
    monkeypatch.setattr(run_apex.socket, "create_connection", disconnected)
    monkeypatch.setattr(feed_breeze, "install_trust", lambda: "truststore")
    monkeypatch.setattr(feed_breeze, "load_credentials", lambda profile: dict(api_key="dummy"))
    monkeypatch.setattr(feed_breeze, "stream_probe", lambda: (True, "dummy handshake"))
    monkeypatch.setattr(feed_breeze, "connect_stream", lambda _: pytest.fail("unauthenticated"))
    from importlib.machinery import ModuleSpec
    fake = SimpleNamespace(BreezeConnect=login, __spec__=ModuleSpec("breeze_connect", None))
    monkeypatch.setitem(sys.modules, "breeze_connect", fake)
    assert not run_apex.cmd_preflight("")
    assert calls == [60] and run_apex.socket.getdefaulttimeout() == previous
    out = capsys.readouterr().out
    assert "NO-GO" in out and "private broker response" not in out


def test_preflight_request_timeout_preserves_explicit_limits_and_guard(monkeypatch):
    import requests
    monkeypatch.setattr(requests.Session, "request", lambda self, method, url, **kw: kw["timeout"])
    assert interlock.patch_requests(timeout=15)
    session = requests.Session()
    assert session.get("https://example.invalid/quotes") == 15
    assert session.get("https://example.invalid/quotes", timeout=60) == 60
    with pytest.raises(interlock.PaperOnlyError):
        session.post("https://example.invalid/order")


@pytest.mark.parametrize("day,missing_future,expected", [
    (22, False, True),   # before the expiry roll
    (23, False, True),   # incomplete following year
    (23, True, False),   # the warning cannot excuse a missing required token
    (25, False, False),  # known holiday
    (26, False, False),  # weekend
])
def test_calendar_gap_is_advisory_in_preflight(monkeypatch, capsys, day, missing_future, expected):
    from contextlib import nullcontext
    from datetime import datetime
    from importlib.machinery import ModuleSpec
    import ssl

    now = datetime(2026, 12, day, 9, 0, tzinfo=config.IST)
    monkeypatch.setattr(config, "now_ist", lambda: now)
    monkeypatch.setattr(config, "NSE_COMPLETE_CALENDARS", frozenset({2026}))
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", False)
    monkeypatch.setattr(run_apex, "port_busy", lambda port: False)
    monkeypatch.setattr(run_apex, "scan_credentials", lambda root: [])
    monkeypatch.setattr(run_apex, "gitignore_note", lambda root: "test")
    monkeypatch.setattr(run_apex.socket, "create_connection", lambda *a, **kw: nullcontext())
    # The socket libraries construct their own SSL contexts when first imported.
    monkeypatch.setattr(ssl.SSLContext, "wrap_socket", lambda *a, **kw: nullcontext())
    monkeypatch.setattr(feed_breeze, "install_trust", lambda: "truststore")
    monkeypatch.setattr(feed_breeze, "load_credentials",
                        lambda profile: dict(api_key="dummy", api_secret="dummy", session_token="dummy"))
    monkeypatch.setattr(feed_breeze, "stream_probe", lambda: (True, "test"))
    monkeypatch.setattr(feed_breeze, "connect_stream", lambda br: None)
    monkeypatch.setattr(feed_breeze, "drop_stream", lambda br: None)
    monkeypatch.setattr(interlock, "patch_requests", lambda **kw: True)

    def token(**kw):
        return ("4.1!False" if missing_future and kw.get("product_type") == "futures" else "4.1!123",)

    br = SimpleNamespace(generate_session=lambda **kw: None, get_stock_token_value=token,
                         get_quotes=lambda **kw: {"Success": [{"ltp": 25000}]})
    fake = SimpleNamespace(BreezeConnect=lambda **kw: br, __spec__=ModuleSpec("breeze_connect", None))
    monkeypatch.setitem(sys.modules, "breeze_connect", fake)
    assert run_apex.cmd_preflight("") is expected
    out = capsys.readouterr().out
    assert ("[WARN] NSE holiday calendar incomplete for 2027" in out) == (day != 22)
    assert ("NO-GO" in out) == (not expected)
    if day == 23:
        assert "2026-12-29 and 2027-01-05" in out
    if missing_future:
        assert "[FAIL] token: NIFTY futures" in out
    if day in (25, 26):
        assert "[FAIL] today is a trading day" in out


@pytest.mark.skipif(sys.platform != "win32", reason="Windows command launcher")
@pytest.mark.parametrize("code,expected", [(1, ["preflight"]), (0, ["preflight", "live"])])
def test_windows_start_requires_successful_preflight(tmp_path, code, expected):
    # Stub only the command target in an isolated folder. No broker or engine is launched.
    root = tmp_path / "Apex Options"
    root.mkdir()
    shutil.copy(Path(run_apex.ROOT) / "ApexOptions.cmd", root)
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(root / ".venv")], check=True)
    (root / "run_apex.py").write_text(
        "import sys\nwith open('calls', 'a') as f: print(sys.argv[1], file=f)\n"
        f"sys.exit({code} if sys.argv[1] == 'preflight' else 0)\n")
    result = subprocess.run([os.environ["COMSPEC"], "/d", "/c", r"Apex Options\ApexOptions.cmd", "start"],
                            cwd=tmp_path, timeout=30)
    assert (root / "calls").read_text().splitlines() == expected
    assert result.returncode == code
