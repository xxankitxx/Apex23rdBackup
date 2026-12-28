"""Exercise the refresh script in a disposable, offline headless browser profile."""
from pathlib import Path
import json
import os
import subprocess
import tempfile
import time

from .display import render
from .rules import PROFILES
from .test_display import pair


def check():
    browser = next(p for p in (Path(os.environ["ProgramFiles"]) / "Google/Chrome/Application/chrome.exe",
                               Path(os.environ["ProgramFiles(x86)"]) / "Microsoft/Edge/Application/msedge.exe")
                   if p.is_file())
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / "view.html"
        script = (Path(__file__).resolve().parents[3] / "apex/static/shadow24.js").read_text("utf8")
        report = dict(day="2026-12-28", asof="10:00:02", status="Tracking",
                      written_at=time.time(), issues=[], comparable=True, steps=1, lag_ms=27, gaps=0,
                      peak_frame=1, peak_budget_us=85000, max_capture_us=1250, peak_prepare_us=1000,
                      peak_publish_us=250, max_excess_us=0,
                      books={name: dict(pair(), rule=rule) for name, rule in PROFILES.items()})
        new_page = render(dict(report, asof="10:01:02", status="Closed", steps=2, peak_frame=2,
                               peak_budget_us=-2000, peak_publish_us=450, max_capture_us=1450,
                               max_excess_us=1450))
        # No server, sockets or live URL. Check the second render and retained search.
        stub = ('query.value="p05_adaptive"; update();'
                'window.fetch=async()=>({ok:true,text:async()=>'
                + json.dumps(new_page).replace("</", "<\\/") + '});')
        after = """
setTimeout(() => {
  const ok = byId('status').textContent === 'Closed' && pairs.length === 24
     && byId('period').textContent.includes('10:01:02')
     && document.body.textContent.includes('Peak at frame 2')
     && document.body.textContent.includes('2.00 ms already late')
     && byId('count').textContent === '1 of 24 pairs'
     && pairs.filter(row => !row.hidden).length === 1
     && document.querySelector('table').tBodies.length === 24
     && document.documentElement.scrollWidth <= window.innerWidth;
  document.body.setAttribute('data-test', ok ? 'pass' : 'fail');
}, 6200);
"""
        path.write_text(render(report).replace("<!-- live-refresh -->",
                        "<script>" + stub + script + after + "</script>"), encoding="utf8")
        for size in ("1440,900", "420,850"):
            run = subprocess.run([str(browser), "--headless", "--no-first-run", "--no-default-browser-check",
                                  "--disable-background-networking", "--disable-extensions", "--disable-sync",
                                  "--user-data-dir=" + str(root / "profile"), "--window-size=" + size,
                                  "--virtual-time-budget=7000", "--dump-dom", path.as_uri()],
                                 capture_output=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
            assert run.returncode == 0 and b'<body data-test="pass">' in run.stdout, (
                size, run.returncode, str(run.stdout[run.stdout.find(b"<body"):][:90]))
            print("24 pairs, refresh, retained filter and width passed:", size)


if __name__ == "__main__":
    check()
