"""Dashboard header: the ATM CE / PE tiles (3 Nov 2026) and the header grid itself.

Static checks only (no browser): the two tiles exist, every header layout places them, every grid-template-areas
in the stylesheet is rectangular (a missing or extra cell silently breaks a CSS grid), and app.js feeds the tiles
from the tick stream for the nearest spot ATM strike and this week's expiry.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "apex", "static")


def _read(name):
    return open(os.path.join(STATIC, name), encoding="utf-8").read()


def _areas(css):
    """Every grid-template-areas value in the stylesheet as a list of rows (each a list of cell names)."""
    out = []
    for m in re.finditer(r"grid-template-areas:\s*((?:\"[^\"]*\"\s*)+)", css):
        rows = [r.split() for r in re.findall(r"\"([^\"]*)\"", m.group(1))]
        out.append(rows)
    return out


def test_tiles_exist_in_the_html():
    html = _read("index.html")
    for i in ("t-ce", "t-pe", "atmce", "atmpe", "cek", "pek", "cesub", "pesub", "ceheld", "peheld"):
        assert f'id="{i}"' in html, i
    # 25 Dec (docs/188): the header is one line (Nifty, VIX, clock, money); the option tiles are in the fold "Market prices"
    assert html.index('id="t-spot"') < html.index('id="t-vix"') < html.index("</header>") < html.index('id="fold-prices"') \
        < html.index('id="t-ce"') < html.index('id="t-pe"') < html.index('id="t-iv"')


def test_every_grid_is_rectangular_and_the_header_is_one_line():
    css = _read("style.css")
    for rows in _areas(css):
        assert len({len(r) for r in rows}) == 1, f"ragged grid-template-areas: {rows}"
    # 25 Dec (docs/188): the header stays at the top; its line of figures is .bar-top, and the strip of warnings is under it
    assert re.search(r"\.bar \{ position: sticky; top: 0;", css)
    assert re.search(r"\.bar-top \{ display: flex;[^}]*min-height: 44px", css)
    assert ".ht-ce   { --acc" in css and ".ht-pe   { --acc" in css
    assert "--c-ce:" in css and "--c-pe:" in css


def test_app_js_feeds_the_tiles_from_the_tick_stream():
    js = _read("app.js")
    assert "const ATM = { ce: -1, pe: -1 }" in js                         # 28 Dec: bid and ask now come from the quote store
    assert "`NIFTY|OPT|${s.w0}|${strike}|`" in js
    assert "Math.ceil((s.spot - 25) / 50) * 50" in js                      # nearest strike, tie to the lower one
    assert 'hdrNum(id === ATM.ce ? "atmce" : "atmpe", px)' in js         # painted on the tick, like Spot
    assert "tile.classList.toggle(\"held\", held)" in js
    for msg in ("chain after the open", "no chain yet", "contract not in the feed", "waiting for a print"):
        assert msg in js, msg
