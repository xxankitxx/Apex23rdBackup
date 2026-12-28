"""Mender of page, 25 Dec, fourth batch: tests/mend_page2_25dec.cjs follows. py -3.13 m4_tests.py ROOT
Three cases of my own second batch pinned the two boxes in the header's line and a VIX change counted from the page's first reading:
tester K2 proved both wrong (K2-17 grade A, K2-19). They pin the new places now. Five new cases: K2-17, K2-18, K2-19, K2-14, K2-11."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
ROOT = sys.argv[1].rstrip('/')
p = ROOT + '/tests/mend_page2_25dec.cjs'
s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s; s = s.replace('\r\n', '\n')
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)

sub("""  A.equal(e.hdrange.innerHTML,'<small>Fut</small><span>H 25479.30<br>L 25347.10</span>');A.match(e.dayrange.textContent,/^H 25479\\.30\\s+·\\s+L 25347\\.10$/);
""", """  A.equal(e.hdrange.innerHTML,'<small>Fut</small>H 25479.30<span>L 25347.10</span>');A.match(e.dayrange.textContent,/^H 25479\\.30\\s+·\\s+L 25347\\.10$/);
""")
sub("""  two();A.match(els.hdrange.innerHTML,/H 25479\\.30<br>L 25347\\.10/);st.S={day:'2026-12-25'};two();A.equal(els.hdrange.innerHTML,'');
});
""", """  two();A.match(els.hdrange.innerHTML,/H 25479\\.30<span>L 25347\\.10/);st.S={day:'2026-12-25'};two();A.equal(els.hdrange.innerHTML,'');
});
test('K2-18 a page opened before 09:15 takes the engine\\'s high and low as they are: a price from before the open is not the day\\'s high, and the header waits for the engine',()=>{
  const els={},$=id=>els[id]||(els[id]={textContent:'',innerHTML:'',dataset:{}}),st={S:{day:'2026-12-24'}},last={};
  const two=new Function('$','nil','fmt','put','setHTML','idOf','last','st',cut('let futHi = null, futLo = null;','\\n}\\n').replace(/\\bS\\b/g,'st.S')+'\\n}\\nreturn updateDayRange;')($,nil,fmt,(el,t)=>{el.textContent=t;},(el,h)=>{el.innerHTML=h;},()=>7,last,st);
  two();last[7]=25555;two();A.equal(els.hdrange.innerHTML,'');                // 08:58: a price is there, the engine has no high and low of today yet
  st.S={day:'2026-12-24',fut_hi:25480.5,fut_lo:25461};last[7]=25470;two();    // 09:15: the engine's first, not 25,555
  A.equal(els.hdrange.innerHTML,'<small>Fut</small>H 25480.50<span>L 25461.00</span>');A.match(els.dayrange.textContent,/^H 25480\\.50\\s+·\\s+L 25461\\.00$/);
  last[7]=25490.2;two();A.match(els.hdrange.innerHTML,/H 25490\\.20<span>L 25461\\.00/);      // a new high between two publications shows at once
  st.S={day:'2026-12-24',fut_hi:25490.2,fut_lo:25461};last[7]=25475;two();A.match(els.hdrange.innerHTML,/H 25490\\.20<span>L 25461\\.00/);
});
""")
sub("""test('panels 235 3 both stand in the header line, each in a box that gives way whole when the line is full; the line under the VIX figure stays out',()=>{
  const head=html.slice(html.indexOf('<div class="bar-top">'),html.indexOf('id="strip"'));
  A.match(head,/id="t-spot"[\\s\\S]*<div class="hgive"><span id="hdrange" title="Nifty futures[^"]*"><\\/span><\\/div>[\\s\\S]*id="t-vix"[\\s\\S]*<div class="hgive first"><span id="vixchg"><\\/span><\\/div>\\s*<nav class="jumps"/);
  A.match(css,/\\.bar-top > \\.hgive \\{[^}]*flex: 0 1 auto;[^}]*flex-wrap: wrap;[^}]*height: 34px;[^}]*overflow: clip;/);
  A.match(css,/\\.bar-top > \\.hgive\\.first \\{ flex-shrink: 1000; \\}/);A.match(css,/\\.hgive:has\\(> span:empty\\) \\{ display: none; \\}/);
  A.match(css,/\\.bar \\.ht-vix \\.sub[^{]*\\{ display: none; \\}/);A.equal((html.match(/id="dayrange"/g)||[]).length,1);
});
""", """test('K2-17 panels 235 3 the two small lines hang under their tiles and take no room in the header\\'s line: no link has to give way to them, at any width',()=>{
  const head=html.slice(html.indexOf('<div class="bar-top">'),html.indexOf('id="strip"'));
  A.ok(!/hgive/.test(html)&&!/hgive|--hg\\b/.test(css));                       // the two boxes that stood in the line (22:46) are gone
  A.match(head,/<div class="ht ht-spot[^>]*id="t-spot"[^>]*>\\s*<span class="lbl">Nifty<\\/span>\\s*<b class="val" id="spot">[^<]*<\\/b>\\s*<span class="sub" id="spotsub"><\\/span>\\s*<span class="hunder" id="hdrange" title="Nifty futures[^"]*"><\\/span>\\s*<\\/div>/);
  A.match(head,/<div class="ht ht-vix[^>]*id="t-vix" title="India VIX\\.">\\s*<span class="lbl">VIX<\\/span>\\s*<b class="val" id="vix">[^<]*<\\/b>\\s*<span class="sub" id="vixsub"><\\/span>\\s*<span class="hunder" id="vixchg"><\\/span>\\s*<\\/div>\\s*<nav class="jumps"/);
  A.match(css,/\\.bar \\.ht > \\.hunder \\{ position: absolute; left: 0; top: 50%; margin-top: 9px; white-space: nowrap;[^}]*font: 500 12px\\/12px var\\(--num\\);/);
  A.match(css,/\\.bar \\.ht > \\.hunder:empty \\{ display: none; \\}/);A.match(css,/\\.bar-top > \\* \\{ flex: none; \\}/);
  A.deepEqual([...css.matchAll(/\\.bar-top > (\\.[\\w-]+)[^{,]*\\{[^}]*\\bflex:/g)].map(m=>m[1]),['.jumps']);      // only the links take the room that is left
  A.ok(![...css.matchAll(/@media[^{]*\\{((?:[^{}]|\\{[^{}]*\\})*)\\}/g)].some(m=>/hunder|hdrange|vixchg/.test(m[1])));      // there at every width
  A.match(css,/\\.bar \\.ht-vix \\.sub[^{]*\\{ display: none; \\}/);A.equal((html.match(/id="dayrange"/g)||[]).length,1);
});
""")
sub("""test('panel 3 beside the VIX figure: its change, and the word FEAR at the fear level; the 5-minute change is the tooltip',()=>{
  const f=new Function('nil','delta','sgn','H',cut('function vixBeside(','function renderHeader(')+';return vixBeside;')(nil,(v,r)=>nil(r)?'':`<b>${(v-r).toFixed(2)}</b>`,x=>(x>0?'+':'')+x.toFixed(2),{VIX_HOT:20});
  A.deepEqual(f(13.6,13.18,.31,false,true),['<b>0.42</b>','India VIX: change since yesterday\\'s close, last 5 minutes +0.31.']);
  A.deepEqual(f(21.3,19.45,.02,true,false),['<b>1.85</b><i>FEAR</i>','India VIX: change since the first reading today. FEAR: at or above 20.']);
  A.deepEqual(f(null,13,0,false,true),['','']);
  A.match(app,/const \\[vh, vt\\] = vixBeside\\(vix, vref, v5, lv === 4, !nil\\(s\\.vix_prev\\)\\); setHTML\\(vc, vh\\);/);
});
""", """test('panel 3 K2-19 under the VIX figure: the word FEAR at the fear level; the change only against yesterday\\'s close, never counted from this page\\'s first reading',()=>{
  const f=new Function('nil','delta','sgn','H',cut('function vixBeside(','function renderHeader(')+';return vixBeside;')(nil,(v,r)=>nil(r)?'':`<b>${(v-r).toFixed(2)}</b>`,x=>(x>0?'+':'')+x.toFixed(2),{VIX_HOT:24});
  A.deepEqual(f(12.71,null,false),['','']);                                   // the engine sends no close yet: nothing, not "+0.01" since this page opened
  A.deepEqual(f(12.71,undefined,false),['','']);
  A.deepEqual(f(12.71,13.07,false),['<b>-0.36</b>','India VIX: -0.36 since yesterday\\'s close.']);
  A.deepEqual(f(25.3,null,true),['<i>FEAR</i>','India VIX. FEAR: at or above 24.']);
  A.deepEqual(f(25.3,23.45,true),['<b>1.85</b><i>FEAR</i>','India VIX: +1.85 since yesterday\\'s close. FEAR: at or above 24.']);
  A.deepEqual(f(null,13,true),['','']);
  A.match(app,/const \\[vh, vt\\] = vixBeside\\(vix, s\\.vix_prev, lv === 4\\); setHTML\\(vc, vh\\);/);
});
test('K2-14 on an expiry day the expiring options end at 15:30: no red "Frozen quotes" for that; it still comes before that time, on other days, and so does a stopped recorder',()=>{
  const h=health(),ok={ce_live:.97,pe_live:.96,frozen:[],lag_s:.4,feed_sync:1,rec_state:0,rec_dropped:0,rec_backlog:0,packet_errors:0},fr={frozen:['25300 PE 2 min','25350 CE 2 min']};
  const two=(x,s)=>{h.renderHealth({...ok},s);h.renderHealth({...ok,...x},s);h.clock.ms+=6000;h.renderHealth({...ok,...x},s);return h.renderHealth.bad;};
  A.equal(two(fr,{now:'2026-12-29 15:32:35',expiry_close:'15:30'}),'');A.match(h.renderHealth.line,/FROZEN: 25300 PE 2 min, 25350 CE 2 min/);      // the fold still lists them
  A.equal(two(fr,{now:'2026-12-29 15:30:00',expiry_close:'15:30'}),'');
  A.equal(two(fr,{now:'2026-12-29 11:00:00',expiry_close:'15:30'}),'Frozen quotes');
  A.equal(two(fr,{now:'2026-12-28 15:32:35',expiry_close:null}),'Frozen quotes');A.equal(two(fr,undefined),'Frozen quotes');
  A.equal(two({...fr,rec_state:-1},{now:'2026-12-29 15:32:35',expiry_close:'15:30'}),'Recorder stopped');
  A.match(app,/\\n  renderHealth\\(s\\.health, s\\);\\n/);
});
test('K2-11 in the closing auction the header calls the index an auction figure, and only then',()=>{
  const m=app.match(/\\n  hdrNum\\("spot", spot\\);\\n(?:  \\/\\/[^\\n]*\\n)*  put\\(\\$\\("t-spot"\\)\\.querySelector\\("\\.lbl"\\), ([^\\n]*)\\);\\n/);A.ok(m,'the line after the index figure');
  const word=phase=>new Function('s','return '+m[1])({phase});
  A.equal(word('CAS-ENTRY'),'Nifty, auction');A.equal(word('CAS-MATCH'),'Nifty, auction');
  for(const p of ['PRE','CTS','POST','CLOSED',undefined,null])A.equal(word(p),'Nifty');
});
""")
t = p + '.new195p'
with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s.replace('\n', '\r\n') if crlf else s)
replace(t, p); print('written tests/mend_page2_25dec.cjs')
