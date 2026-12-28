import re
def ed(p,prs):
    P="D:/ApexOptions/tests/"+p; s=open(P,encoding="utf8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
    for a,b in prs:
        assert s.count(a)>=1,(p,a[:80]); s=s.replace(a,b)
    open(P,"w",encoding="utf8",newline="").write(s.replace("\n","\r\n") if crlf else s)
ed("dashboard_169.cjs",[("w.syncTradePanels(data(118,null),false);assert(dom.get('tcard').hidden&&dom.get('agree').hidden);",
"w.syncTradePanels(data(118,null),false);      // 25 Dec (owner: nothing vanishes): the panels keep their place, but an old trade is never matched\n  assert(!matches('tcard',card));assert(!matches('agree',ag));assert.equal(w.apexPanelData?.card??null,null);")])
ed("live187_panel.cjs",[("'Show all 9 remarks in full'","'Show all 9 remarks'"),("'Show fewer · newest only'","'Show the last three'"),
("el.cmtfeed.scrollHeight=200;click({target:{id:'cmtall'}});                 // closed again and everything fits: no button","el.cmtfeed.querySelectorAll=()=>({length:3});click({target:{id:'cmtall'}});   // 25 Dec: three remarks or fewer always stand in full: no button")])
ed("ui188_glance.cjs",[("for(const w of ['100.0','112.0','+14.0','41.0 %','+4.2 %','10:05'])assert.ok(h.includes(w),w);","for(const w of ['100.0','112.0','+14.0','+4.2 %','10:05'])assert.ok(h.includes(w),w);\n  assert.ok(!h.includes('41.0'));      // 25 Dec: the chance is in the fold (it was 30.1 % against 32.5 % for any option)"),
("  assert.match(glance({...e,cur:{...e.cur,prob:null}}),/not known/);\n",""),
("foldMore(box, \"how to read this table","foldMore(box, \"every strike · how to read this table")])
ed("test_agree_10dec.py",[("""    assert '<section class="agree" id="agree" hidden' in html            # owner: no panel when no trade is on
    assert "sec.hidden = !(v.trade && v.trade.open)" in js
""","""    # 25 Dec (owner: nothing appears or vanishes): the panel keeps its place inside a fold and says "NO TRADE" when flat
    assert '<section class="agree" id="agree"' in html and '<section class="agree" id="agree" hidden' not in html
    assert "sec.hidden = " not in js.split("function renderAgree(", 1)[1].split("function renderMoney(", 1)[0]
""")])
ed("js/voice_card_test.js",[('holding: ["HOLD", "v-ladder"]','holding: ["IN A TRADE", "v-ladder"]'),('["HOLD · OLD PRICE"','["IN A TRADE · OLD PRICE"'),
("""ctx.renderVoice({});
if (!el.hidden) { bad++; console.log("FAIL: no voice should hide the card"); }""","""// 25 Dec: the card never leaves the page. Another trade's words are taken away; the same trade's stay.
ctx.renderVoice({ pos: { key: "K", t_in: 1 } });
if (el.hidden || !el.innerHTML.includes("Waiting for the account")) { bad++; console.log("FAIL: no voice should leave a waiting line"); }""")])
