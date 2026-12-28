// 23 Dec (docs/187 items 1 and 3, docs/186 A10): the owner's panels show figures first and fold the sentences.
// Drives the real functions of voice.js and panels.js over payloads. Reads only apex/static and tests/fixtures.
const assert=require('assert'),fs=require('fs'),path=require('path'),vm=require('vm');
const ST=path.join(__dirname,'..','apex','static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n');
let n=0;const test=(name,fn)=>{fn();n++;console.log('ok',name);};

// a small page: enough of the DOM for the voice card's two parts
class Node{constructor(t){this.tag=t;this.kids=[];this.parentNode=null;this._h='';this.writes=0;this.hidden=true;this.className='';this.open=false;}
  set innerHTML(v){this._h=v;this.writes++;this.kids=[];}get innerHTML(){return this._h;}
  set textContent(v){this._t=v;this._h='';for(const k of this.kids)k.parentNode=null;this.kids=[];}get textContent(){return this._t||'';}
  appendChild(k){k.parentNode=this;this.kids.push(k);return k;}querySelectorAll(){return [];}}
function voice(){
  const card=new Node('section'),stand=new Node('div');
  const ctx={$:id=>id==='voicecard'?card:id==='labstand'?stand:null,document:{createElement:t=>new Node(t)},inr:x=>x==null?'—':'₹'+Math.round(x)};
  vm.createContext(ctx);vm.runInContext(read('voice.js')+'\nthis.renderVoice=renderVoice;this.labStand=labStand;this.plainVoice=plainVoice;',ctx);
  return {card,stand,ctx};
}
const fix=f=>JSON.parse(fs.readFileSync(path.join(__dirname,'fixtures','voice',f+'.json'),'utf8'));

test('voice card: the glance holds no long text; the explanation is in one closed fold',()=>{
  const {card,ctx}=voice(),v={...fix('waiting'),commentary:'A long explanation of the account. '.repeat(12)};
  ctx.renderVoice({voice:v});
  const [live,fold]=card.kids;
  assert.equal(card.kids.length,2);assert.equal(fold.tag,'details');assert.equal(fold.open,false);
  assert.ok(!live.innerHTML.includes('A long explanation'));assert.ok(fold.kids[1].innerHTML.includes('A long explanation'));
  assert.ok(!live.innerHTML.includes('sn-rec'));
  assert.ok(live.innerHTML.includes('What I would do now'));
});
test('voice card: while holding, exits, source and time stay outside the fold; the source history is inside',()=>{
  const {card,ctx}=voice();ctx.renderVoice({voice:fix('holding')});
  const [live,fold]=card.kids;
  for(const w of ['v-ladder','GIVEN BY','HELD FOR'])assert.ok(live.innerHTML.includes(w),w);
  assert.ok(!live.innerHTML.includes('SOURCE HISTORY'));assert.ok(fold.kids[1].innerHTML.includes('SOURCE HISTORY'));
});
test('voice card: a new figure rewrites only the glance, so an open fold stays open and keeps the click',()=>{
  const {card,ctx}=voice(),v=fix('waiting');ctx.renderVoice({voice:v});
  const [live,fold]=card.kids;fold.open=true;const w=fold.kids[1].writes;
  ctx.renderVoice({voice:{...v,capital:(v.capital||0)+500}});
  assert.equal(card.kids[1],fold);assert.equal(fold.open,true);assert.equal(fold.kids[1].writes,w);assert.equal(live.writes,2);
  card.textContent='Voice panel error: x';                          // app.js writes this when a render throws
  ctx.renderVoice({voice:v});assert.equal(card.kids.length,2);assert.ok(card.kids[0].innerHTML.includes('What I would do now'));
});
test('voice card: unreadable trade records are said in words, and only when there are some',()=>{
  const {card,ctx}=voice(),v=fix('waiting');
  ctx.renderVoice({voice:v,book:{trades:3}});assert.ok(!card.kids[0].innerHTML.includes('unreadable'));
  ctx.renderVoice({voice:v,book:{trades:3,unreadable:1}});assert.match(card.kids[0].innerHTML,/1 trade record unreadable<\/b>/);
  ctx.renderVoice({voice:v,book:{trades:3,unreadable:2}});assert.match(card.kids[0].innerHTML,/2 trade records unreadable<\/b>/);
});
test('voice card: books by name, and no command line on the screen',()=>{
  const {stand,ctx}=voice();
  assert.equal(ctx.plainVoice('PUT impulse via apex_edge, spot_orb45.'),'PUT impulse via Pullback book, Opening-range book.');
  assert.equal(ctx.plainVoice('flat: no eligible trigger'),'No trade open. No signal qualifies yet.');
  assert.equal(ctx.plainVoice('apex_edge_x stays'),'apex_edge_x stays');
  ctx.labStand({ok:false,why:"The forecaster's file cannot be read. Is it running? Start it with: py -3.13 -m apex.forecast_lab.live."});
  assert.ok(!stand.innerHTML.includes('py -3.13'));assert.ok(stand.innerHTML.includes('not running'));
});

const js=read('panels.js');
test('premium held up: the card is figures; every sentence of the old card is in the fold',()=>{
  const cut=(a,b)=>js.slice(js.indexOf(a),js.indexOf(b));
  const glance=new Function('const f1=x=>x==null?"–":Number(x).toFixed(1),sgn=(x,d)=>x==null?"–":(x>0?"+":"")+Number(x).toFixed(d==null?1:d),esc=String,oiTag=()=>"";'+cut('function holdGlance(','function renderHold(')+';return holdGlance;')();
  const e={side:'CE',strike:25300,mode:'back',active:true,since_pct:4.2,cur_then_t:'10:05',cur:{p0:100,p1:112,extra:14,oi:'supports',prob:{win10:{p:41}}}};
  const h=glance(e),text=h.replace(/<[^>]+>/g,' ');
  for(const w of ['100.0','112.0','+14.0','+4.2 %','10:05'])assert.ok(h.includes(w),w);
  assert.ok(!h.includes('41.0'));      // 25 Dec: the chance is in the fold (it was 30.1 % against 32.5 % for any option)
  assert.ok(text.length<260,String(text.length));
  const hold=cut('function renderHold(','function foldMore(');
  assert.ok(hold.indexOf('act.map(holdGlance)')<hold.indexOf('const top = h; h = "";')&&hold.indexOf('const top = h; h = "";')<hold.indexOf('holdCard(e, v.record, v)'));
});
test('indicator, shadow and money panels fold their small print',()=>{
  for(const id of ['$("indcbody")','$("indbbody")','$("shbody")'])assert.ok(js.includes('foldMore('+id+','),id);
  assert.ok(js.includes('foldMore(box, "every strike · how to read this table'));
});
test('pair account: the headline is not repeated, and an empty fold is not shown',()=>{
  const {card,ctx}=voice(),v={mode:'OFF',headline:'The account is not running.',lines:[],commentary:'The account is not running.'},c={policy:'pair'};
  ctx.renderVoice({voice:v,conductor:c});
  assert.equal(card.kids[0].innerHTML.split('The account is not running.').length,2);assert.equal(card.kids[1].hidden,true);
  ctx.renderVoice({voice:{...v,commentary:v.headline+' The details cannot be shown right now.'},conductor:c});
  assert.match(card.kids[0].innerHTML,/<p class="v-prose">The details cannot be shown right now\.<\/p>/);
  ctx.renderVoice({voice:{...v,now:{score:3,side:'CE',readings:[]}},conductor:c});assert.equal(card.kids[1].hidden,false);
});
console.log(n+' passed');
