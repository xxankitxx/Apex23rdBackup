"""Optional offline real-browser test. Neither Playwright nor Chrome is needed for launch."""
import os
from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.mark.parametrize("width", [8, 150, "money"])
def test_live_price_frame(width):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed")
    script = Path(__file__).with_name("live_money252.cjs" if width == "money" else "live_price236.cjs")
    probe = subprocess.run(
        [node, "-e", "try { const c=require('playwright').chromium; "
         "process.stdout.write(process.env.UI_CHROME||c.executablePath()); } "
         "catch(e) { if(e.code!=='MODULE_NOT_FOUND') throw e; }"],
        cwd=script.parent, stdout=subprocess.PIPE, check=True, timeout=30,
        encoding="utf-8")
    if not probe.stdout or not Path(probe.stdout).is_file():
        if os.environ.get("UI_CHROME"):
            pytest.fail("UI_CHROME is configured but the browser or Playwright is unavailable")
        pytest.skip("Install Playwright and a local Chromium browser to run this optional check")
    args = [] if width == "money" else ["--options", str(width), "--trace"]
    subprocess.run([node, str(script), *args],
                   cwd=script.parent.parent, check=True, timeout=180)
