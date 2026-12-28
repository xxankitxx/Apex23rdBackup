p="D:/ApexOptions/tests/test_page_25dec.py"; s=open(p,encoding="utf-8",newline="").read()
a='''    assert re.search(r"\\.tradeflash \\{ position: absolute;[^}]*top: 100%", css)
    assert re.search(r"\\.stale-banner \\{ position: absolute;", css)
    assert re.search(r"\\.bar \\{ position: sticky; top: 0;", css)
'''
assert s.count(a)==1
b='''    assert re.search(r"\\.bar \\{ position: sticky; top: 0;", css)


def test_the_warning_and_the_sale_line_have_their_own_strip_and_cover_nothing():
    """Both are boxes of one strip under the header: always there, always 32 px, in the normal flow (coordinator, 25 Dec)."""
    html, css, t = _read("index.html"), _read("style.css"), _Tree(_read("index.html"))
    head = html[html.index('<header class="bar">'):html.index("</header>")]
    assert head.index('class="bar-top"') < head.index('id="snd"') < head.index('id="strip"') < head.index('id="stale"') < head.index('id="tradeflash"')
    assert t.around["stale"][-1] == t.around["tradeflash"][-1] == "strip" and "hidden" not in t.attrs["strip"][1]
    wide = css[:css.index("@media (max-width: 1279px) { .bar-top")]
    assert re.search(r"\\.strip \\{[^}]*height: 32px;", wide) and not re.search(r"\\.strip[^{]*\\{[^}]*display:\\s*none", css)
    for box in (r"\\.stale-banner", r"\\.tradeflash"):
        rules = [b for s, b in re.findall(r"([^{}]*)\\{([^{}]*)\\}", wide) if re.search(box + r"\\s*$", s.strip())]
        assert any("white-space: nowrap" in b and "height: 26px" in b for b in rules), box
        assert not any(re.search(r"position:\\s*(absolute|fixed|sticky)|transform", b) for b in rules), box
    assert not re.search(r"@keyframes tf-in \\{[^@]*transform", css)
    js = _read("folds.js")
    assert "MutationObserver" in js and "flash.title" in js        # a line that is too long drops whole parts; its tooltip has them all
'''
s=s.replace(a,b); open(p,"w",encoding="utf-8",newline="").write(s); print("ok")
