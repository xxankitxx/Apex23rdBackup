'use strict';
// 29 Dec: the header's price row shows the implied volatility again (each leg's IV and delta, the at-the-money IV with its 5-minute
// change and POP / CRUSH, the straddle), and the strip of warnings takes no room while it has nothing to say.
// The real functions of app.js on constructed publications; the page's markup and rules are read as text. No browser, no socket.
//   node tests/header_29dec.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const ST=path.join(__dirname,'../apex/static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n');
const app=read('app.js'),html=read('index.html'),css=read('quotes.css');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i+a.length);assert(i>=0&&j>i,'missing '+a);return app.slice(i,j);};
const line=k=>{const m=app.match(new RegExp('^const '+k+' = .*$','m'));assert(m,'missing const '+k);return m[0];};
let n=0;const test=(name,fn)=>{n++;try{fn();}catch(e){console.error('FAIL',name,'\n',e.message);process.exitCode=1;}};

function page(){
  const els={},$=id=>els[id]??={textContent:'',dataset:{}};
  const code=[...['nil','NFC','NF','fmt','sgn','tone','validPrice','put','QUOTE_MS','recentQuote'].map(line),cut('const H = {','const hms ='),
    'const live={sourceSeen:Date.now()}, INST={7:{key:"NIFTY|OPT|2026-12-29|25500|CE"},8:{key:"NIFTY|OPT|2026-12-29|25500|PE"}}, idOf=key=>+Object.keys(INST).find(id=>INST[id]?.key===key)||-1;',
    cut('function setAtmIds(','function renderHeader('),
    'return {ATM,quotes,INST,paintQuoteExtras:s=>{setAtmIds(s);return paintQuoteExtras(s);},text:id=>$(id).textContent,data:id=>$(id).dataset};'].join('\n');
  const now=Date.now();
  return new Function('$','ATM','quotes','tickDown','isStale',code)($,{ce:7,pe:8},{7:{at:now,px:100},8:{at:now,px:120}},false,()=>false);
}
const hero=(id,iv,delta)=>({id,iv,delta,strike:25500,rr:id===7?'CE':'PE'});
const base={now:'2026-12-29 11:16:54',w0:'2026-12-29',atm:25500,phase:'CTS',spot:25500,spot_range:{age:0},mode:'live',feed:'LIVE'};

test('each leg shows its own IV and delta, from the heroes row of the at-the-money contract',()=>{
  const g=page();g.ATM.ce=7;g.ATM.pe=8;
  g.paintQuoteExtras({...base,heroes:[hero(3,40,.9),hero(7,12.34,.5234),hero(8,13.06,-.4771)],atm_iv:12.7,iv5:.42,
    straddle:{atm:25500,px:260.3,vwap:258,state:'ABOVE VWAP'}});
  assert.equal(g.text('topCEIv'),'IV 12.3 · Δ 0.52');
  assert.equal(g.text('topPEIv'),'IV 13.1 · Δ −0.48');
  assert.equal(g.text('topIv'),'12.70');
  assert.equal(g.text('topIvInfo'),'▲ +0.42 in 5 min');
  assert.equal(g.text('topIvTag'),'Steady');
  assert.equal(g.data('topIvCell').tone,'up');assert.equal(g.data('topIvCell').kind,'Steady');
  assert.equal(g.text('topStraddle'),'260.30');
  assert.equal(g.text('topStraddleInfo'),'+2.3 vs VWAP');
  assert.equal(g.text('topStraddleState'),'Above VWAP');
  assert.equal(g.text('topExpiryLeft'),'Expiry day');
});
test('POP and CRUSH at one whole point in 5 minutes, the rule of the fold tile',()=>{
  const g=page();
  for(const [iv5,info,tag,tone] of [[1,'▲ +1.00 in 5 min','POP','up'],[.99,'▲ +0.99 in 5 min','Steady','up'],[-1,'▼ −1.00 in 5 min','CRUSH','down'],
      [-.99,'▼ −0.99 in 5 min','Steady','down'],[0,'• 0.00 in 5 min','Steady','']]){
    g.paintQuoteExtras({...base,heroes:[hero(7,14,.5),hero(8,14,-.5)],atm_iv:14,iv5});
    assert.equal(g.text('topIvInfo'),info);assert.equal(g.text('topIvTag'),tag);
    assert.equal(g.data('topIvCell').kind,tag);assert.equal(g.data('topIvCell').tone,tone);
  }
});
test('a figure that is not there is a dash, never an old one',()=>{
  const g=page();g.ATM.ce=7;g.ATM.pe=8;
  g.paintQuoteExtras({...base,heroes:[hero(7,12.3,.52),hero(8,13.1,-.48)],atm_iv:12.7,iv5:1.2,straddle:{atm:25500,px:260.3,vwap:258,state:'EXPANDING'}});
  assert.equal(g.text('topIvTag'),'POP');assert.equal(g.text('topStraddleState'),'Expanding');
  g.paintQuoteExtras({now:'2026-12-29 09:00:00',phase:'PRE'});                  // before the open: no chain, no straddle, no expiry
  for(const id of ['topCEIv','topPEIv']) assert.equal(g.text(id),'IV — · Δ —');
  for(const id of ['topIv','topIvInfo','topStraddle','topStraddleInfo','topExpiryLeft']) assert.equal(g.text(id),'—',id);
  assert.equal(g.text('topIvTag'),'');assert.equal(g.text('topStraddleState'),'');
  assert.equal(g.data('topIvCell').kind,'');assert.equal(g.data('topIvCell').tone,'');
  g.paintQuoteExtras({...base,heroes:[hero(7,null,.52)],atm_iv:12.7,iv5:null,straddle:{px:0,vwap:258}});      // parts missing
  assert.equal(g.text('topCEIv'),'IV — · Δ 0.52');assert.equal(g.text('topPEIv'),'IV — · Δ —');
  assert.equal(g.text('topIv'),'—');assert.equal(g.text('topIvInfo'),'—');assert.equal(g.text('topIvTag'),'');
  assert.equal(g.text('topStraddle'),'—');
  g.paintQuoteExtras({...base,straddle:{atm:25500,px:250,vwap:null,state:'EXPANDING'}});
  assert.equal(g.text('topStraddle'),'250.00');assert.equal(g.text('topStraddleInfo'),'VWAP —');assert.equal(g.text('topStraddleState'),'');
  delete g.INST[7];g.paintQuoteExtras({...base,heroes:[hero(-1,9,.1),hero(7,12.3,.52)]});                           // contract not in the feed
  assert.equal(g.text('topCEIv'),'IV — · Δ —');
});
test('stale, rolled or unavailable ATM legs cannot carry the last straddle or IV into the new header',()=>{
  const g=page(),s={...base,heroes:[hero(7,12,.5),hero(8,14,-.5)],atm_iv:13,iv5:1.2,straddle:{atm:25500,px:250,vwap:251,state:'BELOW VWAP'}};
  g.paintQuoteExtras(s);assert.equal(g.text('topIv'),'13.00');assert.equal(g.text('topStraddle'),'250.00');
  for(const extra of [{phase:'PRE'},{phase:'CLOSED'},{blackout:{on:true}},{atm:25550}]) {
    g.paintQuoteExtras({...s,...extra});
    for(const id of ['topIv','topIvInfo','topStraddle','topStraddleInfo'])assert.equal(g.text(id),'—',id);
    assert.equal(g.text('topStraddleState'),'');assert.equal(g.text('topIvTag'),'');
  }
  g.paintQuoteExtras({...s,straddle:{...s.straddle,atm:25450}});assert.equal(g.text('topStraddle'),'—');
  g.paintQuoteExtras({...s,straddle:{...s.straddle,vwap:null}});assert.equal(g.text('topStraddleState'),'');
  g.quotes[8].at-=6000;g.paintQuoteExtras(s);
  assert.equal(g.text('topPEIv'),'IV — · Δ —');assert.equal(g.text('topCEIv'),'IV 12.0 · Δ 0.50');
  assert.equal(g.text('topIv'),'—');assert.equal(g.text('topStraddle'),'—');
});
test('days to the expiry are calendar days from the engine\'s own date',()=>{
  const g=page();
  for(const [now,w0,txt] of [['2026-12-28 15:00:00','2026-12-29','1 day left'],['2026-12-24 09:20:00','2026-12-29','5 days left'],
      ['2026-12-29 15:29:59','2026-12-29','Expiry day'],['2026-12-30 09:00:00','2026-12-29','—']]){
    g.paintQuoteExtras({now,w0});assert.equal(g.text('topExpiryLeft'),txt);
  }
});
test('the futures cell carries the day\'s high and low under the rule of the old header line',()=>{
  const body=cut('function updateDayRange() {','\n}\n');
  assert.match(body,/put\(\$\("topFutRange"\), S && !nil\(S\.fut_hi\) && !nil\(S\.fut_lo\) && futHi !== null && futLo !== null \? `H \$\{fmt\(futHi, 2\)\} · L \$\{fmt\(futLo, 2\)\}` : "H — · L —"\)/);
  assert(app.includes('  paintQuoteStrip();\n  const reading = paintQuoteExtras(s);\n'),'renderHeader fills the new lines with every publication');
});
test('the page has the seven cells in order, every old id, and the new ones once each',()=>{
  const strip=html.slice(html.indexOf('<div class="quote-strip"'),html.indexOf('<div class="strip" id="strip">'));
  const ids=[...strip.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(ids,['topFut','topFutInfo','topFutRange','topStrike','topExpiry','topExpiryLeft','topCEHeld','topCE','topCEInfo','topCEIv',
    'topPEHeld','topPE','topPEInfo','topPEIv','topIvCell','topIv','topIvInfo','topModelStrike','topIvTag','topStraddle','topStraddleInfo','topStraddleState',
    'topSRJump','topSR','topSRInfo']);
  for(const id of ids) assert.equal(html.split(' id="'+id+'"').length,2,id+' twice');
  assert.deepEqual([...strip.matchAll(/<small>([^<]+)/g)].map(m=>m[1].trim()),['Nifty futures','Spot ATM','ATM call','ATM put','Model ATM IV','Model straddle','Nifty S/R']);
  assert.equal((strip.match(/<(span|a) [^>]*class="qc |<a id="topSRJump"/g)||[]).length,7);
  assert.match(css,/\.bar \.quote-strip \{\s*grid-template-columns: 1\.2fr \.8fr 1\.15fr 1\.15fr \.85fr \.9fr \.95fr;/);
  assert.match(css,/font-variant-numeric: tabular-nums/);
  const small=[...(css+read('sr-view.css')).matchAll(/font(?:-size)?:[^;{}]*?(?<![\d.])(\d+(?:\.\d+)?)px/g)].filter(m=>+m[1]<12&&+m[1]>0).map(m=>m[0]);
  assert.deepEqual(small,[],'text under 12 px');
});
test('the strip of warnings takes no room while all of its boxes are hidden, and opens when one shows',()=>{
  assert(css.includes('#strip.is-empty { display: none; }'));
  const src=cut('const alertStrip =','\n}\n')+'\n}';
  const box=h=>({hidden:h}),kids=[box(true),box(true),box(true)],set=new Set();
  const strip={children:kids,classList:{contains:c=>set.has(c),toggle:(c,on)=>on?set.add(c):set.delete(c)}};
  let watcher;class MO{constructor(fn){watcher=fn;}observe(el,o){assert.equal(el,strip);assert.deepEqual(o.attributeFilter,['hidden']);assert(o.subtree&&o.attributes&&o.childList);}}
  new Function('document','MutationObserver',src+'\nif (alertStrip?.children && alertStrip.classList && typeof MutationObserver !== "undefined") { stripEmpty(); new MutationObserver(stripEmpty).observe(alertStrip, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] }); }')
    ({getElementById:id=>id==='strip'?strip:null},MO);
  assert(app.includes('  stripEmpty();\n  new MutationObserver(stripEmpty).observe(alertStrip, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });'));
  assert(set.has('is-empty'),'empty at the start');
  kids[2].hidden=false;watcher();assert(!set.has('is-empty'),'a BOUGHT / SOLD line opens it');
  kids[2].hidden=true;kids[0].hidden=false;watcher();assert(!set.has('is-empty'),'the red warning keeps it open');
  kids[0].hidden=true;watcher();assert(set.has('is-empty'),'closed again');
  kids.push(box(undefined));watcher();assert(!set.has('is-empty'),'the preview\'s SAMPLE DATA label keeps it open');
  const head=html.slice(html.indexOf('<header class="bar">'),html.indexOf('</header>'));
  assert(head.indexOf('class="quote-strip"')<head.indexOf('id="strip"')&&head.indexOf('id="strip"')<head.indexOf('id="stale"'));
  assert(!/<div class="strip[^>]*hidden/.test(head)&&!/class="strip is-empty"/.test(head),'open until the script has looked');
});
test('the S/R panels stand after the score tiles, and the table shows the measured score',()=>{
  const at=id=>{const i=html.indexOf('<section id="'+id+'"');return i>=0?i:html.indexOf('id="'+id+'"');};
  const order=['liveCard','liveTiles','liveSmall','srHistory','srPaper','sessionTrades'].map(at);
  assert(order.every(i=>i>0)&&order.every((v,i)=>!i||v>order[i-1]),'order '+order);
  assert(at('srDay')>at('srHistory')&&at('srDay')<at('srPaper'));
  const sr=read('sr-view.js');
  assert(sr.includes('byPoints:false}')&&!sr.includes('byPoints:true'),'the S/R score is the default list');
  assert(sr.includes("weighted?'Show S/R score':'Show weighted points'"));
  assert.equal(html.split('<th scope="col">Futures level</th><th scope="col">Strength /100</th>').length,3);
  assert(html.includes('aria-pressed="false" hidden>Show weighted points</button>'));
  assert(!/Fut\. level|Points \/15|Rank by points/.test(html+sr));
});
async function rangeChecks(){
  const els={},$=id=>els[id]??={textContent:'',dataset:{}},waiting=[];
  const get=()=>new Promise(resolve=>waiting.push(data=>resolve({ok:true,json:async()=>data})));
  const code=[...['nil','NFC','NF','fmt','validPrice','put'].map(line),
    'let S,REGV=12;const last={},quotes={};',cut('let futHi = null, futLo = null;','setInterval(loadSpotRange,'),
    'return {loadSpotRange,set(s,v=12){S=s;REGV=v;updateDayRange();}};'].join('\n');
  const g=new Function('$','idOf','fetch','setHTML',code)($,k=>k==='NIFTY|SPOT'?2:-1,get,(el,h)=>el.innerHTML=h);
  const s={mode:'live',day:'2026-12-29',phase:'CTS'},row={version:12,day:s.day,high:25000,low:24900};
  for(const phase of ['PRE','PREOPEN']){
    g.set({...s,phase});await g.loadSpotRange();assert.equal(waiting.length,0);
  }
  g.set(s);const old=g.loadSpotRange();g.set({...s,day:'2026-12-30'});waiting.shift()(row);await old;
  assert.equal(els.hdrange.innerHTML,'','a late reply keeps its original date');
  g.set(s);
  for(const extra of [{day:'2026-12-28'},{version:11},{high:0},{low:-1},{low:26000}]){
    const request=g.loadSpotRange();waiting.shift()({...row,...extra});await request;assert.equal(els.hdrange.innerHTML,'');
  }
  const first=g.loadSpotRange(),second=g.loadSpotRange();
  waiting.pop()(row);await second;waiting.pop()({...row,high:27000});await first;
  assert.equal(els.hdrange.innerHTML,'H 25,000.00<span>L 24,900.00</span>','only latest response wins and repaints');
  g.set(s,13);assert.equal(els.hdrange.innerHTML,'','registry rollover');
  g.set(s);const open=g.loadSpotRange();g.set({...s,phase:'PRE'});waiting.shift()(row);await open;
  assert.equal(els.hdrange.innerHTML,'','pre-open suppresses in-flight replies too');
}
rangeChecks().then(()=>{if(!process.exitCode) console.log('header_29dec: '+(n+1)+' checks passed');},
  e=>{console.error('FAIL spot range',e);process.exitCode=1;});
