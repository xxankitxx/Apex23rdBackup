"""25 Dec 2026 (docs/188): one screen, one score. The page order, the closed folds, nothing greyed or hidden, no id lost."""
import json
import os
import re
import sys
from html.parser import HTMLParser

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
STATIC = os.path.join(ROOT, "apex", "static")

# every id the page had on 24 Dec: other scripts look them up, so none may go
IDS_24DEC = """
stale mode snd fut futchg dayrange t-spot spot spotsub t-ce cek atmce cesub ceheld t-pe pek atmpe pesub peheld t-vix
vix vixsub t-iv ivk atmiv ivsub t-clock clock phase clocksub ringarc ringtxt caplabel cap daypnl health dot feed lat
dhealth jumpScores liveJump tradeflash agree agreehint agreebody phold pholdhint pholdbody posband posCall pos
liveAccounts liveProof proofDetails buildStamp proofStatus proofBody recoverScores liveEvidence peerBooks heldcard
marketEvidence insHeadline insContent insOptions insStrike insCall insHow insDetails insFactors insRequirements
insBasket insBasketRows insReadout sessionEvidence sessionPulse sessionRoom sessionZones sessionBreadth sessionQueue
sessionRisk sessionHealth insLedger insLedgerBody insMethod insReview insHistory posann tcard tcardsub tcardhint
tcardbody voicecard swatch swatchhint swatchbody insWatch insWatchStatus sessionWatch insAnchors insPositioning
labglance indc indchint indcbody indb indbhint indbbody fcsec labhint labstand labstrip labplain labnotes labsay
labdetail labfut labopttitle labopttabs labopt labnext labwhatif labdecay labscore fcsay fcgrid fcfoot cmt cmtstate
cmtstatetxt cmtreason cmtgrade cmtgradeltr cmtclock cmtline cmtfill cmtmkentry cmtmkbest cmtmknow cmtdots cmtlinelab
cmtlinel cmtliner cmtfeed cmtall cmtmore cmtmoren cmtside cmtentry cmtentrylines cmtvcard cmtvstate cmtvsince
cmtvscore cmtvn cmtreview cmtreviewrs cmtreviewret cmtreviewlines cmtann tri verdict regime episode advisors champ
refused tracehint futline futbook mmap mmaphint mmapbody shadow shhint shbody idhint idgrid idfoot swhint swline
swlegs swstate swt expiry lad pcr oi force gex qhint qpo qflow qstate qgreeks hwhint hw hw2 sessionTrades tstats tt
lstat books sprt ev laptopalert
"""

# 29 Dec: the owner wants the S/R ranked scores and the S/R shadow books after the score tiles, not above them
ALWAYS = ["recordStrip", "liveCard", "liveTiles", "liveSmall", "srHistory", "srPaper", "sessionTrades", "lights", "oneRemark", "liveAccounts", "evolution", "folds"]


def _read(name):
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        return f.read()


class _Tree(HTMLParser):
    """id -> the ids of the elements around it, and the direct children of <main>."""
    VOID = {"meta", "link", "input", "br", "img", "hr"}

    def __init__(self, html):
        super().__init__()
        self.stack, self.around, self.main, self.attrs, self.order = [], {}, [], {}, []
        self.feed(html)
        assert not self.stack, self.stack

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        i = a.get("id")
        if i:
            assert i not in self.around, "twice on the page: " + i
            self.around[i] = [x for _, x, _ in self.stack if x]
            self.attrs[i] = (tag, a)
            self.order.append(i)
        if self.stack and self.stack[-1][0] == "main":
            self.main.append(i)
        if tag not in self.VOID:
            self.stack.append((tag, i, a))

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        assert self.stack and self.stack[-1][0] == tag, (tag, self.stack[-3:])
        self.stack.pop()


def test_no_id_was_lost_and_none_is_there_twice():
    t = _Tree(_read("index.html"))
    gone = [i for i in IDS_24DEC.split() if i not in t.around]
    assert not gone, gone


def test_the_page_order_is_the_same_held_and_flat():
    t = _Tree(_read("index.html"))
    assert t.main == ALWAYS
    css = re.sub(r"/\*.*?\*/", "", _read("style.css"), flags=re.S)
    assert "cmt-on" not in css                                        # no rule moves a panel when a trade opens
    assert not re.search(r"body\.holding[^{]*\{[^}]*(grid-template-areas|order\s*:)", css)


def test_every_other_panel_is_in_one_closed_fold_with_a_live_figure():
    html = _read("index.html")
    t = _Tree(html)
    folds = [i for i in t.order if i.startswith("fold-")]
    assert len(folds) >= 8
    for i in folds:
        tag, a = t.attrs[i]
        assert tag == "details" and "open" not in a and t.around[i][-1] == "folds", i
        head = html[html.index(f'id="{i}"'):]
        head = head[:head.index("</summary>")]
        assert re.search(r"<b>[^<]{3,40}</b>", head), i
        assert ('data-glance="' in head) != ('id="fig-' in head), i   # exactly one writer
    js = _read("folds.js")
    for k in re.findall(r'id="fig-([a-z]+)"', html):
        assert re.search(r"\n    " + k + r":", js), k
    for i in ("posband", "voicecard", "tcard", "agree", "heldcard", "marketEvidence", "swatch", "phold", "cmt", "trace", "vortex",
              "labglance", "fcsec", "indc", "indb", "mmap", "oimap", "ladder", "straddle", "shadow", "comparison", "ideas", "liveProof",
              "tape", "heavy", "t-ce", "t-pe", "t-iv"):
        assert any(x.startswith("fold-") for x in t.around[i]), i


def test_a_closed_fold_never_prints_a_second_total():
    """25 Dec: "LIVE scores 25400 Call -9.61 ... Put +8.07 ... 6/6 factors" stood beside the card's +35 and read as another total."""
    html, js = _read("index.html"), _read("folds.js")
    assert "LIVE scores" not in html
    title = html[html.index('id="fold-evidence"'):]
    assert re.sub(r"<[^>]+>", "", title[title.index("<summary>"):title.index("</summary>")]) == "Market evidence"      # and the figure folds.js writes
    evidence = js[js.index("    evidence:"):js.index("    straddle:")]
    assert "in the total`" in evidence and "x.id === 'evidence'" in evidence and "score" not in evidence
    inside = title[title.index('id="marketEvidence"'):]
    assert "The six rows (one of the nine readings)" in inside[:inside.index("</summary>")]


def test_links_and_flash_and_banner():
    t = _Tree(_read("index.html"))
    for href in re.findall(r'<a href="#([^"]+)"', _read("index.html")):
        assert href in t.around, href
    css = _read("style.css")
    for i in ("tradeflash", "stale", "laptopalert"):
        assert "main" not in t.around[i] and i not in t.main
    assert re.search(r"\.bar \{ position: sticky; top: 0;", css)


def test_the_warning_and_the_sale_line_have_their_own_strip_and_cover_nothing():
    """Both, and the laptop's own note, are boxes of one strip under the header: 32 px, in the normal flow. 29 Dec: with all three
    hidden the strip takes no room (it stood as an empty dark band); app.js sets the class, quotes.css has the rule."""
    html, css, t = _read("index.html"), _read("style.css"), _Tree(_read("index.html"))
    head = html[html.index('<header class="bar">'):html.index("</header>")]
    assert head.index('class="bar-top"') < head.index('id="snd"') < head.index('id="strip"') < head.index('id="stale"') < head.index('id="laptopalert"') < head.index('id="tradeflash"')
    assert t.around["stale"][-1] == t.around["laptopalert"][-1] == t.around["tradeflash"][-1] == "strip" and "hidden" not in t.attrs["strip"][1]
    wide = css[:css.index("@media (max-width: 1279px) { .bar-top")]
    assert re.search(r"\.strip \{[^}]*height: 32px;", wide) and not re.search(r"\.strip[^{]*\{[^}]*display:\s*none", css)
    for box in (r"\.stale-banner", r"\.laptopalert", r"\.tradeflash"):
        rules = [b for s, b in re.findall(r"([^{}]*)\{([^{}]*)\}", wide) if re.search(box + r"\s*$", s.strip())]
        assert any("white-space: nowrap" in b and "height: 26px" in b for b in rules), box
        assert not any(re.search(r"position:\s*(absolute|fixed|sticky)|transform", b) for b in rules), box
    assert not re.search(r"@keyframes tf-in \{[^@]*transform", css)
    assert "#strip.is-empty { display: none; }" in _read("quotes.css") and 'classList.toggle("is-empty", empty)' in _read("app.js")
    js = _read("folds.js")
    assert "MutationObserver" in js and "flash.title" in js        # a line that is too long drops whole parts; its tooltip has them all


def test_the_header_keeps_one_line_and_its_words_give_way_before_its_figures():
    """25 Dec, 1536 px wide: the day's figure broke over three lines and ran into "Live". Now nothing wraps and nothing shrinks; the words
    "Paper capital" and the links leave at fixed widths, worked out for the longest values (measured at nine widths from 1280 to 2560)."""
    html, css = _read("index.html"), _read("style.css")
    head = html[html.index('<div class="bar-top">'):html.index('id="strip"')]
    links = head[head.index('<span class="links">'):head.index('id="liveJump"')]
    assert links.count("<a ") == 6 and links.index("</span>") > links.rindex("</a>")        # the Panels menu is outside: it never leaves
    assert re.search(r"\.bar-top \{[^}]*white-space: nowrap", css) and ".bar-top > * { flex: none; }" in css
    assert re.search(r"\.money \{[^}]*flex: none", css) and not re.search(r"#daypnl \{[^}]*(min-width|white-space: normal)", css)
    assert re.search(r"\.links \{[^}]*flex-wrap: wrap[^}]*overflow: clip", css)               # a longer line still: the last link drops out of sight
    gone = {sel: int(px) for px, body in re.findall(r"@media \(max-width: (\d+)px\) \{((?:[^{}]*\{[^{}]*\})+)\s*\}", css)
            for sel in (".m-label", "#voicecard", "#fcsec", "#liveAccounts", "#liveCard", "#sessionTrades") if re.search(re.escape(sel) + r"[^{}]*\{ display: none", body)
            and ("m-label" in sel or ".jumps a" in body)}
    assert gone == {".m-label": 1799, "#voicecard": 1759, "#fcsec": 1759, "#liveAccounts": 1619, "#liveCard": 1399, "#sessionTrades": 1339}, gone


def test_results_are_whole_rupees_and_the_exact_figure_is_the_tooltip():
    js = _read("app.js")
    # Doc 219 adds paise to fee arithmetic in the reconciliation and detailed
    # receipt. The headline, compact result column and all other panels still
    # show whole rupees, with the exact result in the tooltip.
    assert 'title="${sinr2(ta.net)}' in js and '>${sinr(ta.net)}' in js
    details = ("Fees of ${inr2(", "The account lost ${inr2(", "Effect on ${qty} units before fees",
               "Gross ${sinr2(gross)}", "Won after fees <b", "Lost after fees <b",
               "Fees already deducted <b", "Average net per trade <b")
    for m in re.finditer(r"(?:sinr2|inr2|accountExact\.format)\(", js):
        line = js[js.rindex("\n", 0, m.start()) + 1:js.index("\n", m.start())]
        before = line[:m.start() - (js.rindex("\n", 0, m.start()) + 1)]
        if js.index("function ttOutcome(") < m.start() < js.index("function renderTrades(") and any(k in line for k in details):
            continue
        assert re.match(r"\s*(const|function) ", line) and ("inr2 =" in line or "const tip" in line) or before.endswith('title="${'), line.strip()[:160]
    assert "maximumFractionDigits:0" in js[js.index("const accountINR"):js.index("const accountExact")]


def test_nothing_is_greyed_faded_or_hidden_when_the_data_is_old():
    css = re.sub(r"/\*.*?\*/", "", _read("style.css"), flags=re.S)
    assert not re.search(r"grayscale\(|saturate\(", css)
    for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
        if "body.stale" in sel or "lab-stale" in sel:
            assert not re.search(r"display:\s*none|opacity|filter", body), sel
        m = re.search(r"(?<![-a-z])opacity:\s*0?\.\d+", body)
        if m:                                                          # decoration only, never text
            assert re.search(r"::before|::after|\.seg|pg-scale|track i|tc-arw|%|from|to|\.pos", sel), (sel.strip(), m.group(0))


def test_no_text_under_twelve_pixels():
    css = re.sub(r"/\*.*?\*/", "", _read("style.css"), flags=re.S)
    small = [m.group(0) for m in re.finditer(r"font(?:-size)?:[^;{}]*?(?<![\d.])([1-9]|1[01])(?:\.\d+)?px(?!\s*[,)])", css)
             if not re.search(r"\b(1[2-9]|[2-9]\d)(\.\d+)?px", m.group(0))]
    assert not small, small
    for v in ("--fs-2xs", "--fs-xs", "--fs-sm"):
        assert float(re.search(v + r":\s*([\d.]+)px", css).group(1)) >= 12


def test_scripts_in_order_and_guarded_by_the_launcher():
    html = _read("index.html")
    js = re.findall(r'<script src="/static/([^"]+)"', html)
    assert js[0] == "book-names.js" and js.index("panel-state.js") == 1
    assert js.index("insight-model.js") < js.index("insights.js") < js.index("live-card.js")
    assert js.index("score-trail.js") < js.index("live-card.js") < js.index("folds.js")
    css = re.findall(r'href="/static/([^"]+\.css)"', html)
    assert css[0] == "style.css" and css.index("panel-state.css") < css.index("twins.css") and "live-card.css" in css
    import run_apex
    assert {"book-names.js", "panel-state.js", "panel-state.css", "live-card.js", "live-card.css", "score-trail.js",
            "score-trail.css", "folds.js", "sr-history.js", "sr-view.js", "sr-view.css", "sr-paper-view.js", "sr-paper.css"} <= run_apex.DASHBOARD_ASSETS
    assert "sr-paper.js" not in js  # Observer owns the account, never the browser.
    assert js.index("sr-history.js") < js.index("sr-view.js") < js.index("insights.js")
    assert "sr-view.css" in css
    assert run_apex.missing_dashboard_files(STATIC) == []


def test_help_text_matches_the_words_on_the_card():
    html = _read("index.html")
    how = html[html.index('id="insHow"'):html.index('id="insDetails"')]
    for w in ("HOLD", "AGAINST", "SPLIT", "TAKE", "STAY AWAY", "NO CLEAR LEAD", "not proven", "sells nothing"):
        assert w in how, w
    assert how.count("<li>") == 3 and "HOLD · WEAK" not in html


def test_preview_can_show_a_real_score():
    from apex import preview_server as P
    assert P.recorded_command(8788) is None and P.recorded_command(8780) is None      # never a live port
    cmd = P.recorded_command(8785, "flat")
    if cmd is not None:                                                               # node and the recordings are on this laptop
        assert cmd[1].endswith("server.mjs") and cmd[cmd.index("--scenario") + 1] == "flat"
        assert os.path.samefile(cmd[cmd.index("--static") + 1], STATIC)


@pytest.fixture(scope="module")
def sample():
    from apex import preview_server as P
    return P, P.Sample()


def _at(sample, i):
    P, S = sample
    t = S.m.t0 + i + 0.5
    plain = lambda x: json.loads(json.dumps(x, allow_nan=False, default=P._plain))      # noqa: E731  what goes over the wire
    return plain(S.state(t)), plain(S.files(t)), t


def test_the_sample_is_labelled_on_the_page():
    from apex import preview_server as P
    page = P.page(1_766_638_000_000)
    assert page.count(P.SAMPLE_TAG) == 1 and "SAMPLE DATA" in P.SAMPLE_TAG and "<title>SAMPLE DATA" in page
    assert page.index("window.Date=class") < page.index("/static/app.js")               # the page runs on the sample's clock
    assert page.index('id="strip"') < page.index(P.SAMPLE_TAG) < page.index("</header>")  # in the strip: always in sight, over nothing


def test_the_sample_sends_what_all_nine_readings_need(sample):
    from apex import config
    P, S = sample
    s, f, t = _at(sample, P.SHOW_FROM + 10)
    assert s["mode"] == "live" and s["feed"] == "LIVE" and abs(s["published_s"] - t) < 0.01          # it had none: the page then had no score
    assert all(isinstance(s[k], (int, float)) for k in ("gateway_time_s", "engine_age_ms", "feed_age_ms", "atm")) and s["w0"] > s["now"][:10]
    assert len(s["heroes"]) == 10 and all(0 < h["bid"] < h["ask"] and h["bqty"] > 0 for h in s["heroes"])
    assert 0 <= s["health"]["lag_s"] < 1 and s["health"]["on_battery"] is None                       # no false battery alarm
    p = s["pos"]
    assert p["src"] in config.PAIR_BOOKS and p["premium_target_pct"] == 20 and p["premium_stop_pct"] == 10 and p["max_hold_s"] == 1800
    assert any(r["tag"] == "held" for r in s["forecast"]["rows"]) and s["conductor"]["alignment"]["rows"] and s["voice"]["now"]["side"]
    assert len(f["nifty_breadth"]["stocks"]) == 50 and f["nifty_breadth"]["anchors"]["future"]["pivots"]
    assert f["agree"]["agree"] and f["side_watch"]["calls"] and f["premium_hold"]["n_active"] == 1 and f["trade_card"]["ready"]
    assert all(v.get("made") is not None and v.get("day", s["now"][:10]) == s["now"][:10] for v in f.values())      # the sample's own day, never an old file
    rows = s["conductor"]["parallel"]
    assert [r["book"] for r in rows] == list(config.panel_books(s["now"][:10])) and rows[0]["holding"] and all(r["label"] and r["active"] for r in rows)
    assert s["commentary"]["items"][0]["t"] <= t and [e["k"] for e in s["events"]][:2] == ["ENTRY", "EXIT"]


def test_the_sample_sells_as_the_books_rule_says(sample):
    P, S = sample
    d = S.a.deals[2]
    assert d["pos"]["src"] == "apex_edge" and (d["sold"] - d["buy"] == 1800 or "TARGET" in d["row"]["reason"] or "STOP" in d["row"]["reason"])
    s, f, _ = _at(sample, d["sold"])
    assert s["pos"] is None and s["book"]["trades"] == 3 == len(s["trades"]) and s["trades"][0]["true_fill"] and s["commentary"] is None
    assert s["events"][0]["k"] == "EXIT" and re.search(r"account after charges ₹[+-][\d,]+\.\d\d", s["events"][0]["x"])
    assert s["voice"]["mode"] == "WAITING" and {w["src"] for w in s["voice"]["waits"]} == {"apex_edge", "spot_orb45"} and f["agree"]["trade"]["open"] is False
    s, _, _ = _at(sample, d["sold"] + P.PAUSE + 1)
    assert s["pos"]["t_in"] > d["row"]["t_out"] and s["book"]["open"]
