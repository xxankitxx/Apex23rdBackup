import re
def edit(p,f):
    s=open(p,encoding='utf-8',newline='').read(); crlf='\r\n' in s; s=s.replace('\r\n','\n'); n=f(s); assert n!=s,p
    open(p,'w',encoding='utf-8',newline='').write(n.replace('\n','\r\n') if crlf else n)
def cut(s,a,b,new): i=s.index(a); j=s.index(b,i+1); return s[:i]+new+s[j:]
def ui(s):
    s=cut(s,'def _templates(css, selector):','def test_glance_and_held_rows','''def _order(html, *ids):
    at = [html.index(f'id="{i}"') for i in ids]
    assert at == sorted(at), ids


def test_the_card_comes_first_then_the_same_order_in_every_state():
    """25 Dec (docs/188): replaces the grid templates of 12 Nov to 23 Dec. The live card leads; the commentary, the
    held card, the forecast and every other panel sit in closed folds, so a purchase or a sale moves nothing."""
    html, css = _read("index.html"), _read("style.css")
    _order(html, "liveCard", "liveTiles", "liveSmall", "sessionTrades", "lights", "oneRemark", "liveAccounts", "folds",
           "posband", "voicecard", "tcard", "agree", "heldcard", "marketEvidence", "swatch", "phold", "cmt", "futline", "labglance", "fcsec")
    assert "cmt-on" not in css and "pos pos" not in css


''')
    s=cut(s,'def test_text_only_panels_sit_under_the_charts():','def test_lab_does_not_use_the_trigger_amber():','''def test_text_only_panels_sit_low():
    """23 Dec (docs/187 item 3), kept on 25 Dec: the wall of text (indicator breaches) comes after the forecast and the chart."""
    html = _read("index.html")
    _order(html, "sessionTrades", "futline", "fcsec", "indc", "indb", "shadow")


''')
    s=cut(s,'def test_stale_lab_reuses_the_frozen_treatment():','def test_index_has_the_lab_containers():','''def test_stale_lab_is_not_greyed():
    """25 Dec (owner: "many panels still remain greyed out"): a stopped forecaster says so in words; no figure is faded."""
    css = _read("style.css")
    assert "lab-stale" not in css and "grayscale(" not in css


''')
    # the fixed heights of rows that now live in folds
    s=s.replace('body\\.holding \\.heldcard:not\\(\\[hidden\\]\\)','body\\.holding \\.heldcard:not\\(\\[hidden\\]\\)')
    return s
edit('tests/test_ui_layout.py',ui)
def hdr(s):
    s=s.replace('''    assert html.index('id="t-spot"') < html.index('id="t-ce"') < html.index('id="t-pe"') < html.index('id="t-vix"')''',
'''    # 25 Dec (docs/188): the header is one line (Nifty, VIX, clock, money); the option tiles are in the fold "Market prices"
    assert html.index('id="t-spot"') < html.index('id="t-vix"') < html.index("</header>") < html.index('id="fold-prices"') \\
        < html.index('id="t-ce"') < html.index('id="t-pe"') < html.index('id="t-iv"')''')
    a=s.index('def test_every_grid_is_rectangular'); b=s.index('\ndef ',a+5)
    return s[:a]+'''def test_every_grid_is_rectangular_and_the_header_is_one_line():
    css = _read("style.css")
    for rows in _areas(css):
        assert len({len(r) for r in rows}) == 1, f"ragged grid-template-areas: {rows}"
    assert re.search(r"\\.bar \\{ position: sticky;[^}]*display: flex", css)
    assert ".ht-ce   { --acc" in css and ".ht-pe   { --acc" in css
    assert "--c-ce:" in css and "--c-pe:" in css

'''+s[b:]
edit('tests/test_header_atm.py',hdr)
edit('tests/test_moneymap_13dec.py',lambda s:s.replace('''    assert css.count('"mmap') == 6 and ".mmap { grid-area: mmap;" in css''','''    assert ".mmap {" in css and html.index('id="fold-money"') < html.index('id="mmap"')      # 25 Dec: in a closed fold'''))
def rev(s):
    s=s.replace('''    assert 0 < html.index('id="phold"') < html.index('id="posband"')      # the first panel in main''','''    # 25 Dec (docs/188): one screen; this panel sits in the closed fold "Before a trade", whose title shows its side
    assert 0 < html.index('id="fold-before"') < html.index('id="phold"') < html.index('id="fold-remarks"')''')
    a=s.index('    css = open(os.path.join(ROOT, "apex", "static", "style.css")',s.index('def test_panel_is_wired_at_the_top')); b=s.index('    js = open(',a)
    return (s[:a]+s[b:]).replace('def test_panel_is_wired_at_the_top','def test_panel_is_wired')
edit('tests/test_revisit_7dec.py',rev)
edit('tests/test_tradecard_13dec.py',lambda s:s.replace('''css.count('"tcard') == 6 and ".tcard { grid-area: tcard;" in css''','''".tcard {" in css and html.index('id="fold-trade"') < html.index('id="tcard"')   # 25 Dec: in a closed fold'''))
