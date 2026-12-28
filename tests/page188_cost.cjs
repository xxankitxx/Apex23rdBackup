// 23 Dec: the page stops work nobody can see, and the pair account is described in its own words.
// Runs the real functions of app.js and insights.js. Reads only apex/static (or the folder given as the first argument).
const assert=require('assert'),fs=require('fs'),path=require('path');
const ST=process.argv[2]||path.join(__dirname,'..','apex','static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n');
const app=read('app.js'),ins=read('insights.js');
const cut=(s,a,b)=>{const i=s.indexOf(a);assert.ok(i>=0,'missing: '+a);const j=s.indexOf(b,i);assert.ok(j>i,'missing: '+b);return s.slice(i,j);};
let n=0,bad=0;const test=(name,fn)=>{n++;try{fn();}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).split('\n')[0]);}};
const esc=x=>String(x??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');

function loop(){
  const c={asked:0,drawn:0},away=new Set(),doc={hidden:false};
  const api=new Function('requestAnimationFrame','away','document','anim','S','drawTriangle',cut(app,'let spinning = false;','\nfunction drawTriangle(')+'\nreturn {spin,frame};')
    (()=>c.asked++,away,doc,{t:0},{},()=>c.drawn++);
  return {...api,c,away};
}
test('the triangle loop runs once per frame while in view, and is started only once',()=>{
  const l=loop();l.spin();l.spin();l.spin();assert.equal(l.c.asked,1);
  l.frame(100);assert.deepEqual(l.c,{asked:2,drawn:1});l.spin();assert.equal(l.c.asked,2);
});
test('out of view it asks for no more frames; back in view it starts again',()=>{
  const l=loop();l.spin();l.away.add('tri');l.frame(100);l.spin();
  assert.deepEqual(l.c,{asked:1,drawn:0});
  l.away.delete('tri');l.spin();assert.equal(l.c.asked,2);l.frame(200);assert.equal(l.c.drawn,1);
});
test('render and the return to view both restart the loop',()=>{
  assert.match(app,/if \(id === "tri"\) spin\(\);/);
  assert.match(cut(app,'renderAccounts(s); //','\n}'),/\n  spin\(\);/);
});
test('links at the top: a hidden panel loses its link, the followed link is lit, nothing is written twice',()=>{
  const nodes={liveAccounts:{hidden:false},fcsec:{hidden:true}};let writes=0,watch=null;const on={};
  const link=id=>{const at={href:'#'+id};let h=false;return {at,get hidden(){return h;},set hidden(v){writes++;h=v;},getAttribute:k=>at[k],hasAttribute:k=>k in at,
    setAttribute(k,v){writes++;at[k]=v;},removeAttribute(k){writes++;delete at[k];}};};
  const links=[link('liveAccounts'),link('fcsec')],loc={hash:'#liveAccounts'};
  new Function('document','$','location','window','MutationObserver',cut(app,'const jumpLinks =','\nconst away = new Set();'))
    ({querySelectorAll:()=>links},id=>nodes[id],loc,{addEventListener:(k,f)=>on[k]=f},class{constructor(f){watch=f;}observe(){}});
  assert.deepEqual(links.map(a=>a.hidden),[false,true]);assert.equal(links[0].at['aria-current'],'location');
  const w=writes;watch();assert.equal(writes,w);
  nodes.fcsec.hidden=false;loc.hash='#fcsec';watch();on.hashchange();
  assert.deepEqual(links.map(a=>[a.hidden,a.at['aria-current']]),[[false,undefined],[false,'location']]);
});
test('panels far down the page wait; the position band, trade card, agreement, premium and commentary never do',()=>{
  const css=read('insights.css'),m=/main > :is\(([^)]*)\) \{\s*content-visibility:auto;/.exec(css);assert.ok(m,'no content-visibility rule');
  const html=read('index.html'),names=m[1].split(',');
  for(const id of ['#posband','#tcard','#agree','#phold','#cmt','.pos','.tcard','.agree','.phold','.cmt'])assert.ok(!names.includes(id),id);
  for(const s of names)assert.ok(s[0]==='#'?html.includes('id="'+s.slice(1)+'"'):new RegExp('<section class="'+s.slice(1)+'[ "]').test(html),s+' is not on the page');
});

const pair={policy:'pair',features:[],members:[{book:'apex_edge'},{book:'spot_orb45'}]};
function accounts(cd){
  const host={};
  new Function('prEsc','tone',cut(app,'const accountINR =','function renderRefused(')+';return renderSummitLive;')(esc,()=>'')(host,cd);return host.hh;
}
const row=book=>({book,label:'Row '+book,active:true,holding:false,pending:false,trades:0,gross:0});
const inputs={peers:['Bank Nifty'],tape:true,paused:false,history_s:60,required_s:1140,turn_busy:true,turn_held_s:60};
test('five accounts: the pair is not described with the old account’s entry check',()=>{
  const h=accounts({...pair,parallel:[row('conductor'),row('conductor_y23')],inputs});
  assert.match(h,/Takes every signal of its two books/);
  assert.doesNotMatch(h,/Advanced Entry|Summit|building history|Pressure source|limited/);
  assert.match(accounts({...pair,parallel:[row('conductor')],inputs:{...inputs,paused:true}}),/limited"[^>]*>Data gap · no new entries/);
  const old=accounts({policy:'summit',features:['entry'],parallel:[row('conductor')],inputs});
  assert.match(old,/Advanced Entry needs/);assert.match(old,/building history 1\/19 min/);
});
const peers=()=>{const w={};new Function('window','document','prEsc',cut(app,'const REF_BOOK =','function refWhy('))(w,{getElementById:()=>null},esc);return w.ApexPeers;};
test('flat: the pair’s two books are listed, not "roster unverified"',()=>{
  const flat=c=>peers().flatStatus({champion:'conductor',conductor:c});
  assert.equal(flat(pair).status,'Flat · 2 books listed');assert.match(flat(pair).detail,/^Pullback \/ Opening range/);
  for(const members of [[],[{book:'apex_edge'}],[{book:'apex_edge'},{book:'apex_edge'}],[{book:'apex_edge'},{book:'x'}],null])
    assert.match(flat({...pair,members}).status,/roster unverified/);
  assert.match(flat({...pair,policy:'summit'}).status,/roster unverified/);
});
test('held: the estimate says whose history it is without naming the old account’s entry rule',()=>{
  const text=S=>{const f=new Function('S','prEsc','REF_BOOK','fmt','sgn','tone','netOwn','netPercent','netChange','netAge','winShown','ratchetMapHtml',
    cut(app,'const pairLive =','function probHud(')+'\nreturn netHud({src:"apex_edge",win_chance:{}},{},"","");')
    (S,esc,{apex_edge:'Pullback'},String,String,()=>'',()=>false,String,()=>'',()=>'',()=>'',()=>'');return f;};
  const p=text({conductor:pair}),o=text({conductor:{policy:'summit'}});
  assert.doesNotMatch(p,/Advanced Entry|Summit|No recorded assessment/);
  assert.match(p,/Signal taken as given<\/b> This account has no entry check of its own\./);
  assert.match(o,/Advanced Entry still needs its own results/);assert.match(o,/Advanced Entry changes which trades qualify/);
});
test('a reading with weight 0 never counts and never looks as if it did; the others are as before',()=>{
  // 25 Dec: the grey chip that said so went with the old box (docs/194). The same promise, on what the new card draws.
  const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word",log=console.log;console.log=()=>{};
  const {E,page,memory,heldOf}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,heldOf}')(require,__dirname);console.log=log;
  const ids=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'],q=page(memory(),false);
  q.w.ApexEvidence.callTotal=()=>{
    const rows=[...ids.map(id=>({id,label:id,weight:id==='books'?0:1,x:id==='lab'?null:.6})),{id:'winchance',label:'New',weight:0,x:-1}];
    const v=rows.filter(r=>r.weight>0&&r.x!=null),total=100*v.reduce((a,r)=>a+r.x,0)/v.length;
    return {total,n:v.length,of:8,holding:true,rows,...E.callState(total,v.length,true)};
  };
  q.w.ApexInsights.update(heldOf(102));
  const v=q.view(),row=id=>v.rows.find(r=>r.id===id),on=v.rows.filter(r=>r.counted);
  assert.deepEqual([row('books').points,row('books').counted,row('books').state],[null,false,'none']);assert.match(row('books').say,/not counted in the total/);
  assert.equal(row('winchance'),undefined);                                                  // the two that never count have no tile
  assert.deepEqual([row('lab').points,row('lab').counted,row('lab').state],[null,false,'waiting']);
  assert.deepEqual([v.shown,on.length,on.reduce((a,r)=>a+r.points,0)],['+60',7,60]);         // and the total is the seven that do
});
test('the call’s record counts only trades taken under this version of the call; older ones are kept and named',()=>{
  const store={'apex.liveCall.v1':'an old record, left alone','apex.liveCall.v2':JSON.stringify({v:1,trades:{A:{d:'2026-12-23',b:'take',w:1},B:{d:'2026-12-24',b:'take',w:0,v:2}}})};
  const localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v;}};
  const line=new Function('model','callCfg','localStorage','frame',cut(ins,"const recordKey=",'  // The six-row score in the fold')+';return recordLine;')
    ({callRecord:()=>({rows:[{id:'C',b:'away',won:true},{id:'A',b:'away',won:false}]}),CALL:{version:2}},{version:2},localStorage,{reviews:[]});
  const h=line({mode:'live',now:'2026-12-24 10:00:00'});
  assert.match(h,/<span>TAKE 0 won of 1 · NO CLEAR LEAD 0 won of 0 · STAY AWAY 1 won of 1<\/span>/);
  assert.match(h,/1 under an older version of the call, not counted here/);
  const saved=JSON.parse(store['apex.liveCall.v2']).trades;assert.equal(store['apex.liveCall.v1'],'an old record, left alone');
  assert.equal(saved.A.b,'take');assert.equal(saved.A.v,1);assert.deepEqual(saved.C,{d:'2026-12-24',b:'away',w:1,v:2});
});
test('held on a premium plan: the word ENTRY stands under the entry mark',()=>{
  const el=()=>({style:{},dataset:{}}),E={rail:el(),railcap:el(),raill:el(),railm:el(),railr:el(),railnow:el(),railseg:el(),railmid:el(),railarm:el()};
  new Function('E','put','fmt','sgn','clamp','effectivePlan',cut(app,'function renderRail(','  if (p.on_spot) return')+'}\nreturn renderRail;')
    (E,()=>{},String,String,(x,a,b)=>Math.max(a,Math.min(b,x)),()=>'')({},{exit_plan:'source',premium_stop_pct:10,premium_target_pct:20,ret_pct:-2});
  assert.equal(Math.round(parseFloat(E.railm.style.left)),33);assert.equal(E.railm.style.left,E.railmid.style.left);
});
test('from the true-fill day an account card gives its money once; before it, the estimates stay',()=>{
  const r={...row('conductor'),trades:1,gross:-144,funded_net:-150,depth_priced:1,depth_net:-151};
  assert.doesNotMatch(accounts({...pair,parallel:[{...r,true_fills:true}],inputs}),/All-in net|Depth net/);
  assert.match(accounts({...pair,parallel:[r],inputs}),/All-in net est[^]*Depth net est/);
});
test('the record of the word stands under Entry review all day, after the close too',()=>{
  assert.match(cut(ins,'  function history() {','\n  function changes('),/set\(el\('insHistory'\),recordLine\(state\)\+/);
});
test('comparison books: an unreadable trade record is said, never a blank or a 0',()=>{
  const host={},draw=new Function('$','ADV','C','inr','tone',cut(app,'function renderBookRows(','function renderBooks(')+';return renderBookRows;')
    (()=>host,{},{},v=>'Rs'+v,()=>'');
  draw({champion:'a',variants:[{name:'a',pnl_rs:0,unreadable:1},{name:'b',pnl_rs:50,unreadable:2},{name:'c',pnl_rs:0}]});
  const rows=host.hh.split('<div class="book').slice(1);
  assert.match(rows[0],/>unreadable<\/span>/);assert.doesNotMatch(rows[0],/Rs0/);
  assert.match(rows[1],/2 unreadable<\/span>/);assert.match(rows[1],/>Rs50</);assert.match(rows[2],/>Rs0</);assert.doesNotMatch(rows[2],/unreadable/);
});
test('no developer text on the page: commands, engine reasons and book ids are put in plain words',()=>{
  assert.doesNotMatch(app.replace(/\/\/.*$/gm,''),/py -3\.13/);
  const words=new Function(cut(app,'const PLAIN_WHY =','const isStale =')+';return {PLAIN_WHY,plainFlat};')();
  assert.equal(words.plainFlat('flat: no eligible trigger'),'Flat, no signal qualifies yet');assert.equal(words.plainFlat(null),'Flat, no signal qualifies yet');
  assert.equal(words.plainFlat('flat after a loss'),'flat after a loss');
  const human=new Function('councilEntry',cut(app,'function humanReason(','  if (r === "no episode")')+'}\nreturn humanReason;')(()=>null);
  assert.equal(human('flat: no eligible trigger',{}),'No signal qualifies yet.');
  for(const b of ['apex_edge','spot_orb45'])assert.ok(words.PLAIN_WHY[b]);
  assert.match(app,/class="pb-fill"\$\{p\.why \? ` title="\$\{prEsc\(p\.why\)\}"/);
});
const net=(w,old)=>new Function('S','prEsc','REF_BOOK','fmt','sgn','tone','dur','dmy','put','ratchetMapHtml',
  cut(app,'function refreshNet(','function probHud(')+'\nreturn {hud:w=>netHud({src:"apex_edge",win_chance:w},w,"",""),refreshNet};')
  ({conductor:old?{policy:'summit'}:pair},esc,{apex_edge:'Pullback'},(x,n=0)=>Number(x).toFixed(n),(x,n=0)=>(x>0?'+':'')+Number(x).toFixed(n),()=>'',String,
    d=>d.slice(8)+'/'+d.slice(5,7),(el,v)=>{el.textContent=v;},()=>'');
const own={method:'summit_net_v1',basis:'pair',src:undefined,book_n:41,book_won:22,book_p:53.7,trades:98,days:33,first:'2026-11-09',last:'2026-12-23',earlier:{n:918,won:353,first:'2024-11-14',last:'2026-10-16'}};
const heldPair={...own,source:'held estimate',p:75,p_show:75,model_p:95,paid:168.85,bid:187.2,gain_pct:10.87,held_s:608,age:.5,
  band:{lo:80,hi:100,n:36,won:27,days:21,happened:75,low:60,high:88}};
const oldWords=/Exits \+ Pressure|Advanced Entry|no record of its own yet|squared|95%/;
test('pair card, held: the counted share, its count, the range, and no word of the old account',()=>{
  const h=net().hud(heldPair);
  assert.match(h,/Trades like this that ended in profit<\/div>\s*<div class="netHeadline"><strong>75%/);
  assert.match(h,/27 of 36 of these two books' own trades, 21 days/);
  assert.match(h,/Pair's own record to 23\/12 · Pullback overall 22 of 41/);assert.match(h,/netEarlier"[^>]*>Pullback, two earlier years rebuilt: 353 of 918</);
  assert.match(h,/Likely range<\/div><div class="netMetric">60–88%/);
  assert.match(h,/count of past trades, not a forecast.*five steps.*a little kind/);
  assert.doesNotMatch(h,oldWords);assert.doesNotMatch(h,/undefined|NaN|null/);
  const el={set hh(v){this.html=v;this.n=(this.n||0)+1;},kids:{},querySelector(q){return this.kids[q]??={style:{setProperty(){}}};}},f=net().refreshNet;
  f(el,{src:'apex_edge',win_chance:heldPair});f(el,{src:'apex_edge',win_chance:{...heldPair,bid:188}});
  assert.equal(el.n,1);assert.equal(el.kids['.netBid'].textContent,'₹188.00');
  assert.equal(el.kids['.netChange'].textContent,"Pair's own record to 23/12 · Pullback overall 22 of 41");
});
test('pair card, first minute and unavailable',()=>{
  const a=net().hud({...own,source:'entry reference',p:53.7,p_show:53.7});
  assert.match(a,/<strong>54%/);assert.match(a,/22 of 41 trades of this book ended in profit/);assert.doesNotMatch(a,oldWords);assert.doesNotMatch(a,/undefined|NaN|null/);
  const u=net().hud({method:'summit_net_v1',basis:'pair',p:null,p_show:null,source:'unavailable',reason:'No fresh bid'});
  assert.match(u,/<strong>—<\/strong><span>Unavailable/);assert.match(u,/No fresh bid/);assert.doesNotMatch(u,oldWords);assert.doesNotMatch(u,/undefined|NaN|null/);
});
test('without basis "pair" the net card is the old one',()=>{
  const {basis,...w}=heldPair,h=net({},1).hud({...w,p:95,validated:167,tested_days:32,brier:.14,brier_flat:.23});
  assert.match(h,/Historical net win · best bids and offers/);assert.match(h,/Exits \+ Pressure · base 54%/);assert.match(h,/mean squared probability error/);
});
if(bad){console.log(bad+' of '+n+' FAILED');process.exit(1);}
console.log('PASS '+n+' page cost and pair wording cases');
