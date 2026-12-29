// 25 Dec: the live card (live-card.js) and the line of its total (score-trail.js), without a browser. Every figure is made up.
const A=require('assert'),fs=require('fs'),path=require('path'),S=path.join(__dirname,'..','apex','static');
const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);
const {create,mount,words,CFG}=w.ApexScoreTrail,L=w.ApexLiveCard;
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,4).join(' '));}};
const box=()=>{const o={};return {o,getItem:k=>o[k]??null,setItem(k,v){o[k]=v;}};};
const T=1766554614.2,K='25500 PUT|2026-12-29|1';

// ---- the line
const rig=(store=box())=>{let c=0;const k=create({store,clock:()=>c});return {k,store,go(s,v,x={}){c=s;return k.push({key:K,tin:T,at:T+s,total:v,n:9,of:9,whole:true,...x});},wait(s){c+=s;}};};
test('three readings joining after the purchase are not a move since the purchase',()=>{const r=rig();r.go(.5,62,{n:6,whole:false});r.go(1,62,{n:6,whole:false});A.equal(r.k.view().start,null);A.equal(words(r.k.view()).since,'Waiting for all the answers');
  r.go(3,44);let v=r.k.view();A.deepEqual([v.start.v,v.start.change,v.step,v.hi.v,v.lo.v,v.start.atStart,v.b.length],[44,0,0,44,44,true,3]);r.go(4,50);v=r.k.view();A.deepEqual([v.start.change,v.step],[6,6]);A.match(words(v).since,/^\+6 since the first full score \(was \+44\)$/);A.equal(words(v).plain,'+6 since the first full score');});
test('a held reading that never answers does not block the count for ever, and the count of answers is said',()=>{const r=rig();for(let s=0;s<=CFG.settle;s++)r.go(s,10,{n:7,whole:false});A.equal(r.k.view().start.v,10);r.go(30,20,{n:8});A.match(words(r.k.view()).since,/on 7 answers/);A.match(words(r.k.view()).long,/on 7 answers/);A.equal(r.k.view().step,0);});
test('a page opened late does not claim the purchase, and waits for its own readings',()=>{const r=rig();r.go(300,5,{n:3,whole:false});r.go(301,40);const v=r.k.view();A.deepEqual([v.start.atStart,v.start.v,v.start.change],[false,40,0]);A.match(words(v).since,/ since \d\d:\d\d \(was \+40\)$/);});
test('the total is the last one given; older and impossible ones are refused',()=>{const r=rig();r.go(5,10);A.equal(r.go(4,90),false);for(const v of [null,NaN,'5',101])A.equal(r.go(6,v),false);A.equal(r.go(-3,5),false);A.equal(r.k.view().total,10);});
test('the arrow: against the total a minute ago, never against one before the count began',()=>{const r=rig();r.go(0,-60,{whole:false});for(let s=1;s<=60;s++)r.go(s,s);A.equal(r.k.view().back,null);r.go(61,61);A.equal(r.k.view().back,60);r.go(140,5);A.equal(r.k.view().back,null);});
test('six hours: at most 400 pieces, extremes kept, fits the store',()=>{const r=rig();let hi=-1e9;for(let s=0;s<21600;s+=.56){const v=90*Math.sin(s/97)*Math.cos(s/1301);hi=Math.max(hi,v);r.go(s,v);}r.k.save();const v=r.k.view();A.ok(v.b.length<=400&&v.b.length>200);A.equal(v.hi.v,Math.round(hi));A.ok(r.store.o[CFG.store].length<CFG.bytes);});
test('reload: the same trade goes on with its gap; another trade starts clean',()=>{const r=rig();for(let s=0;s<200;s++)r.go(s,s/4);r.k.save();const q=rig(r.store);A.equal(q.k.load(K,T+210),true);let v=q.k.view(K);A.deepEqual([v.total,v.old,v.start.v,v.b.length],[50,true,0,200]);
  q.go(230,60);v=q.k.view();A.deepEqual([v.start.v,v.total,v.step,v.b.length],[0,60,0,201]);const z=rig(r.store);z.go(230,60,{key:'other'});A.equal(z.k.view().b.length,1);A.equal(rig(r.store).k.load(K),false);});
test('damaged or future storage is dropped',()=>{const r=rig();for(let s=0;s<50;s++)r.go(s,s);r.k.save();const g=r.store.o[CFG.store];
  for(const f of [s=>s.slice(0,90),s=>s.replace('"w":1','"w":3'),s=>{const j=JSON.parse(s);j.b[3][1]=500;return JSON.stringify(j);},s=>{const j=JSON.parse(s);j.l[0]+=9999;return JSON.stringify(j);},()=>'null']){const b=box();b.setItem(CFG.store,f(g));const q=rig(b);q.go(60,1);A.equal(q.k.view().b.length,1);}});
test('a gap breaks the line; the canvas is drawn once a second at most',()=>{const moves=[];let clears=0;const g2=new Proxy({},{get:(o,k)=>k==='moveTo'?x=>moves.push(x):k==='clearRect'?()=>clears++:k in o?o[k]:()=>{},set:(o,k,v)=>{o[k]=v;return true;}});const nodes={},h={classList:{add(){}},querySelector:q=>nodes[q]??={getContext:()=>g2}};
  const m=mount(h,{watch:f=>f(600,100)}),r=rig();for(let s=0;s<20;s++)r.go(s,1);for(let s=40;s<60;s++)r.go(s,2);m.draw(r.k.view());A.equal(moves.length,1+1+2);const c=clears;r.go(59.4,3);m.draw(r.k.view());A.equal(clears,c);r.go(60.2,3);m.draw(r.k.view());A.equal(clears,c+1);});

// ---- the card
const g={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const {STATES,RIG}=g;
const NAMES={name:c=>({apex_edge:'Pullback after a strong Nifty move',spot_orb45:"Break of the first 45 minutes' range"})[c]||c,short:c=>({apex_edge:'Pullback',spot_orb45:'Opening range'})[c]||c};w.ApexBooks=NAMES;
const ctl=(store=box())=>{let c=0;const k=L.control({store,clock:()=>c,wall:()=>T+c});return {k,store,step:(v,t,s)=>{if(s!=null)c=s;return k.step(v,t);}};};
const once=q=>ctl().step(...STATES[q]).m;
test('every state gives the same nine tiles in the same order, and none is empty',()=>{for(const q of Object.keys(STATES)){const m=once(q);A.equal(m.tiles.length,9,q);A.equal(m.tiles.map(t=>t.name).join(),L.NINE.map(x=>x[1]).join(),q);for(const t of m.tiles)A.ok(t.text,q);A.equal(m.small.length,3,q);A.ok(m.name&&m.own&&m.leg&&(m.word||m.alt),q);}});
test('the heading is the complete name of the book, the contract is beside it',()=>{A.equal(once('split').name,NAMES.name('apex_edge'));A.equal(once('index').name,NAMES.name('spot_orb45'));A.equal(once('split').leg,'25500 PUT');A.equal(once('flat').name,'No trade open');A.equal(once('flat').dashed,true);});
test('FOR minus AGAINST is the printed total in every state that prints it; the tiles that count add up to it',()=>{for(const q of Object.keys(STATES)){const m=once(q);if(m.plus==null)continue;const T1=+m.total.replace('−','-');A.equal(m.plus-m.minus,T1,q);}A.equal(once('split').plus,15);});
test('parts that do not add up are not printed',()=>{const v=RIG.view(RIG.FOR);v.rows=v.rows.map((r,i)=>i?r:{...r,points:r.points+1});const m=ctl().step(v,RIG.trade()).m;A.deepEqual([m.plus,m.minus,m.total],[null,null,v.shown]);});
test('held for, split, against: the word is the score’s own, never made here',()=>{A.equal(once('for').word,'HOLD');A.equal(once('split').word,'SPLIT');A.equal(once('against').word,'AGAINST');const v=RIG.view(RIG.FOR,{word:''});v.word='';const m=ctl().step(v,RIG.trade()).m;A.deepEqual([m.word,m.alt],['','NO WORD YET']);});
test('one reading missing keeps its place, says it does not count, and the rest still add up',()=>{const m=once('missing'),t=m.tiles[1];A.deepEqual([t.wait,t.hollow,t.sub,t.bar],[true,false,'waiting · 42 s',0]);A.equal(m.count,'8 of 9 answered');A.equal(m.plus-m.minus,+m.total);});
test('nine of nine answered: every tile carries its points and nothing else, and together they are the total',()=>{for(const q of ['for','split','against']){const m=once(q);A.equal(m.count,'9 of 9 answered');A.ok(m.tiles.every(t=>/^(▲ \+\d+|▼ −\d+|● 0)$/.test(t.text)&&t.sub===''&&!t.wait&&!t.hollow),q);A.equal(m.tiles.reduce((n,t)=>n+Number(t.text.slice(2).replace('−','-')),0),Number(m.total.replace('−','-')),q);A.equal(m.fresh,'Live');}});
test('eight answered and the market evidence waiting is a normal state: no word of alarm, no old tag, no step in the line',()=>{for(const q of ['eight','reload']){const c=ctl();for(let s=1;s<9;s++)c.step(RIG.view(RIG.FOR,{at:T+s}),RIG.trade({heldS:s}),s);const r=c.step({...STATES[q][0],at:T+9},RIG.trade({heldS:9}),9),m=r.m;A.deepEqual([m.count,m.word,m.fresh,m.age,m.hollow,r.line.step],['8 of 9 answered','HOLD','Live','',false,0],q);A.deepEqual([m.tiles[0].text,m.tiles[0].wait,m.tiles[0].hollow],['Last +4',true,false],q);A.match(m.tiles[0].sub,/^waiting · \d+ s$/);A.ok(m.tiles.slice(1).every(t=>!t.wait&&!t.sub),q);A.equal(m.plus-m.minus,+m.total,q);}
  const m=once('reload').tiles[0];A.deepEqual([m.text,m.sub,m.tone],['–','','none']);});
test('page opened again in mid-trade: the reading that is still waiting keeps its last answer, with its true age',()=>{const c=ctl();for(let s=1;s<40;s++)c.step(RIG.view(RIG.FOR,{at:T+s}),RIG.trade({heldS:s}),s);c.k.save();const m=ctl(c.store).step(RIG.view(RIG.FOR.map((x,i)=>i?x:null),{at:T+99}),RIG.trade({heldS:99}),0).m;A.deepEqual([m.tiles[0].text,m.tiles[0].wait,m.tiles[0].sub],['Last +4',true,'waiting · 60 s']);A.equal(m.count,'8 of 9 answered');
  const o=ctl(c.store).step(RIG.view(RIG.FOR.map((x,i)=>i?x:null),{at:T+950,held:true}),RIG.trade({fill:T+900}),0).m;A.equal(o.tiles[0].text,'–');});
test('five answers of which three take a side are a real total: kept, and drawn without a hole',()=>{const c=ctl();let r;for(let s=1;s<30;s++)r=c.step({...STATES.five[0],at:T+s},RIG.trade({heldS:s}),s);A.equal(STATES.five[0].thin,true);A.ok(r.line&&r.line.b.length>=28);r=c.step(null,RIG.trade({heldS:31}),31);A.equal(r.m.total,STATES.five[0].shown);});
test('a pause keeps the word and the total and says how old they are; the word is the view’s own, so the health check agrees',()=>{const v=RIG.view(RIG.FOR,{ageMs:14000,state:'paused',word:'HOLD',tone:'none'}),m=ctl().step(v,RIG.trade()).m;A.deepEqual([m.word,m.alt,m.wordTone,m.age,m.fresh,m.mirror,m.tone],['HOLD','','old','paused · 14 s old','PAUSED',true,'none']);});
test('flat: the other side of the same strike stands beside the candidate; a short silence dates it, a long one or another candidate removes it',()=>{const c=ctl(),t=STATES.flat[1],v=STATES.flat[0];let o=c.step(v,t,0).m.other;A.deepEqual([o.leg,o.text,o.more,o.tone],['25500 CALL','▼ −31','STAY AWAY','against']);o=c.step({...v,other:null,at:T+612},t,12).m.other;A.deepEqual([o.leg,o.text,o.more,o.tone],['25500 CALL','−31','12 s old','none']);A.equal(c.step({...v,other:null,at:T+613,strike:25450},t,13).m.other.text,'–');A.equal(c.step({...v,other:null,at:T+700},t,100).m.other.text,'–');});
test('the card says itself what its big number is, for the page’s health check: the view’s now, an earlier one, or none',()=>{const c=ctl(),go=(q,s)=>{const m=c.step(...STATES[q],s).m;return [m.shows,m.mirror];};A.deepEqual(go('for',0),['now',true]);A.deepEqual(go('other',2),['before',false]);A.deepEqual(go('sold',3),['now',true]);A.deepEqual(go('flat',9),['now',true]);A.equal(ctl().step(...STATES.other).m.shows,'none');
  const w0={...STATES.for[0],total:null,shown:'–',word:'',answered:0,state:'waiting',at:null,rows:[]},m=ctl().step(w0,RIG.trade()).m;A.deepEqual([m.shows,m.total,m.word,m.alt],['now','–','','WAITING']);});
test('what the sale would bring: said once, “about” for an estimate, and only what the bids can take',()=>{const c1=o=>ctl().step({...STATES.for[0],sale:o},RIG.trade()).m.money.c;A.equal(c1({net:2190,units:715,of:715,ageMs:900,est:true}),'If sold now, after charges about +₹2,190');A.equal(c1({net:null,units:390,of:715,ageMs:900}),'Bids seen take only 390 of 715');A.equal(c1({net:-900,units:715,of:715,ageMs:14000}),'If sold now, after charges −₹900 · 14 s old');A.equal(c1(null),'If sold now: waiting for bids');});
test('the levels are the levels of the futures: the card says so and prints the futures price they are measured from',()=>{const one1=lv=>ctl().step({...STATES.for[0],levels:lv},RIG.trade()).m.small[1],lv=STATES.for[0].levels;let q=one1(lv);A.deepEqual([q.label,q.text,q.more],['FUTURES LEVELS · NOW 25,410','▲ 40 to 25,450 · ▼ 10 to 25,400','']);
  q=one1({...lv,above:{...lv.above,away:.3,at:25410}});A.equal(q.text,'▲ at 25,410 · ▼ 10 to 25,400');q=one1({...lv,ageMs:42000});A.deepEqual([q.label,q.more],['FUTURES LEVELS · NOW 25,410','42 s old']);q=one1({...lv,price:null});A.equal(q.label,'FUTURES LEVELS');q=one1(null);A.deepEqual([q.label,q.text],['FUTURES LEVELS','Waiting for the levels']);A.equal(once('closed').small[1].label,'FUTURES LEVELS');});
test('stocks: the usual line has the orders beside it, a longer one has them under it; a line of two rows takes the whole card, and the orders wait under the pointer',()=>{const m1=s=>ctl().step({...STATES.for[0],stocks:{line:s},queue:{line:'Buyers lead'}},RIG.trade()).m.small[2];let q=m1('62% of Nifty for it · 30% against');A.deepEqual([q.text,q.more,q.long,q.tip],['62% of Nifty for it · 30% against','Buyers lead',false,'62% of Nifty for it · 30% against']);
  const long='47% of Nifty for it · 3% against · 50% seen · HDFCBANK, RELIANCE +5 missing';q=m1(long);A.deepEqual([q.text,q.more,q.long,q.tip],[long,'',true,long+' · Buyers lead']);q=m1('38% of Nifty for it · 28% against · 66% seen');A.deepEqual([q.text,q.more,q.long],['38% of Nifty for it · 28% against · 66% seen','Buyers lead',true]);A.equal(m1('Cash market closed at 15:30').text,'Cash market closed at 15:30');});
test('the market evidence after a reload says in how many seconds it answers, with or without its last points',()=>{const v=RIG.view(RIG.FOR.map((x,i)=>i?x:null)),c=ctl();v.rows=v.rows.map((r,i)=>i?r:{...r,waitS:8});let q=c.step(v,RIG.trade()).m.tiles[0];A.deepEqual([q.text,q.sub],['–','ready in 8 s']);
  const d=ctl();for(let s=1;s<9;s++)d.step(RIG.view(RIG.FOR,{at:T+s}),RIG.trade({heldS:s}),s);const w1=RIG.view(RIG.FOR.map((x,i)=>i?x:null),{at:T+9});w1.rows=w1.rows.map((r,i)=>i?r:{...r,waitS:5});q=d.step(w1,RIG.trade({heldS:9}),9).m.tiles[0];A.equal(q.sub,'ready in 5 s');A.notEqual(q.text,'–');A.equal(q.wait,true);});
test('after the close the two books are not said to wait for anything',()=>{const t={...STATES.closed[1],waits:[{src:'apex_edge',side:'PE',points:25,text:null,used:null}]};A.deepEqual(ctl().step(null,t).m.waits,[]);});
test('a book that is done for the day or stands at its level says so in words',()=>{const w1=x=>ctl().step(null,RIG.flat({waits:[{src:'apex_edge',side:'PE',points:25,text:null,used:null,...x}]})).m.waits[0];for(const x of [{used:true},{state:'done today',text:'both sides were bought today.'}]){const q=w1(x);A.deepEqual([q.text,q.used,q.points],['done for today',true,null]);}A.equal(w1({points:0}).text,'in its buying zone');A.equal(w1({src:'spot_orb45',points:0}).text,'at its level now');A.equal(w1({points:1}).text,'1 point away');A.equal(w1({points:null,text:'still collecting prices.'}).text,'still collecting prices.');});
test('after a sale a different candidate supplies all current points, the receipt remains separate',()=>{
  const c=ctl();c.step(...STATES.for,0);
  const r=c.step(...STATES.sold,2),m=r.m;
  A.deepEqual([m.status,m.total,m.leg,m.small[0].label,m.small[0].text],['flat','+24','25450 PUT','LAST TRADE','+₹20,810']);
  A.equal(r.line,null);A.match(m.foot,/^SOLD /);A.equal(m.waits.length,2);
  A.deepEqual(m.tiles,ctl().step(STATES.sold[0],RIG.flat(),2).m.tiles);
  const after=c.step({...STATES.sold[0],at:T+2000,shown:'+12',total:12},STATES.last[1],3).m;
  A.equal(after.total,'+12');A.ok(after.mirror);
});
test('the old held view during a sale event cannot lend the new candidate its score',()=>{
  const c=ctl();c.step(...STATES.for,0);
  const m=c.step(STATES.for[0],STATES.sold[1],2).m;
  A.equal(m.total,'–');A.ok(m.tiles.every(x=>x.text==='–'));A.match(m.foot,/^SOLD /);
});
test('the name the trade view gives is used when the table does not know the code',()=>{A.equal(ctl().step(null,RIG.trade({src:'conductor',name:'the account',status:'pending'})).m.name,'the account');});
test('a reading that goes quiet without its old points keeps the last ones, dated',()=>{const c=ctl();c.step(...STATES.for,0);const v=RIG.view(RIG.FOR.map((x,i)=>i===1?null:x),{at:T+630});const m=c.step(v,RIG.trade(),30).m;A.equal(m.tiles[1].text,'Last +7');A.equal(m.tiles[1].sub,'waiting · 30 s');A.equal(m.tiles[1].wait,true);});
test('a previous negative reading is excluded visibly and loses its arrow until a new answer arrives',()=>{
  const c=ctl(), values=RIG.FOR.map((x,i)=>i?x:-.45); // Nine equal parts of 100 give −5 points.
  c.step(RIG.view(values,{at:T+1}),RIG.trade(),1);
  const idle=c.step(RIG.view(values.map((x,i)=>i?x:null),{at:T+7}),RIG.trade(),7).m;
  const t=idle.tiles[0];
  A.deepEqual([t.text,t.hint,t.points,t.bar,t.tone],['Last −5','Excluded · 6 s',null,0,'none']);
  A.equal(idle.plus-idle.minus,+idle.total.replace('−','-'));
  const back=c.step(RIG.view(values,{at:T+8}),RIG.trade(),8).m.tiles[0];
  A.deepEqual([back.text,back.points,back.wait],['▼ −5',-5,false]);
  A.ok(!back.hint.includes('Excluded'));
});
test('age: tag from 3 s, hollow and OLD with the time and no word after 60 s',()=>{let m=once('old8');A.deepEqual([m.age,m.hollow,m.word],['8 s old',false,'HOLD']);m=once('lost');A.deepEqual([m.age,m.hollow,m.word,m.fresh],['',true,'','OLD']);A.match(m.alt,/^OLD \d\d:\d\d:\d\d$/);A.ok(m.tiles.every(t=>t.hollow));A.ok(m.money.hollow&&/^OLD \d\d:/.test(m.money.tag));});
test('a view that stands still grows old by itself, even when it says it is fresh',()=>{const c=ctl();A.equal(c.step(...STATES.for,0).m.age,'');A.equal(c.step(...STATES.for,9).m.age,'9 s old');const m=c.step(...STATES.for,75).m;A.ok(m.hollow&&m.word==='');});
test('a score of another strike, side, expiry or purchase is never shown as this trade’s',()=>{for(const x of [{strike:25400},{side:'CE'},{expiry:'2027-01-05'},{fill:T+900},{held:false}]){const v={...STATES.for[0],...x},m=ctl().step(v,RIG.trade()).m;A.deepEqual([m.total,m.alt,m.mirror],['–','WAITING',false],JSON.stringify(x));}});
test('while another option’s score stands there, this trade’s own last total stays, marked OLD',()=>{const c=ctl();c.step(...STATES.for,0);const m=c.step(...STATES.other,2).m;A.equal(m.total,STATES.for[0].shown);A.match(m.alt,/^OLD /);A.equal(m.word,'');});
test('a new purchase of the same option does not inherit the old total or line',()=>{const c=ctl();c.step(...STATES.for,0);const r=c.step(null,RIG.trade({fill:T+900}),2);A.equal(r.m.total,'–');A.equal(r.line,null);});
test('reload in a trade: total, tiles and line come back before the first new score, marked old',()=>{const c=ctl();for(let s=1;s<40;s++)c.step(RIG.view(RIG.FOR,{at:T+s}),RIG.trade({heldS:s}),s);c.k.save();const r=ctl(c.store).step(null,RIG.trade({heldS:50}),0);A.equal(r.m.total,STATES.for[0].shown);A.match(r.m.alt,/^OLD /);A.equal(r.m.tiles[0].text,'▲ +4');A.ok(r.line.b.length>30&&r.line.old);A.equal(r.line.start.atStart,true);});
test('a reload with a receipt still shows the current candidate. Closing time retains a labelled final card',()=>{
  const c=ctl();c.step(RIG.view(RIG.FOR,{at:T+1015}),STATES.for[1],0);c.k.save();
  for(const k of [c,ctl(c.store)]){
    const m=k.step(...STATES.last,3).m;
    A.deepEqual([m.status,m.total,m.small[0].text],['flat','+24','+₹20,810']);
    A.equal(k.step(...STATES.signal,4).m.status,'pending');
  }
  A.equal(ctl(c.store).step(...STATES.closed,3).m.total,'+41');
});
test('observed option high and low appear on the live trade only',()=>{
  const m=ctl().step(STATES.for[0],{...STATES.for[1],best:147.25,premiumHigh:147.25,premiumLow:121.1},1).m;
  // 29 Dec: they stand on the price board as their own tiles, with the floor and the lock on the STOP tile; the line under the card is empty while held
  const tile=(q,k)=>q.board.find(x=>x.k===k);
  A.deepEqual([tile(m,'best').text,tile(m,'low').text,m.foot],['₹147.25','₹121.10','']);A.equal(once('flat').board,null);A.equal(once('flat').hit,null);
  const hold={...STATES.for[1],entry:136.65,premiumHigh:161.10,floor:null,floorArms:136.65*1.18};
  A.match(tile(ctl().step(STATES.for[0],hold,1).m,'stop').sub,/lock arms at ₹161\.25/);
  A.match(tile(ctl().step(STATES.for[0],{...hold,floor:149.05},1).m,'stop').sub,/floor ₹149\.05 armed/);
});
test('a trade with an unknown age does not look fresh',()=>{const m=ctl().step(STATES.for[0],RIG.trade({ageMs:null})).m;A.deepEqual([m.fresh,m.money.tag],['AGE UNKNOWN','age unknown']);});
test('flat: not bought, how near the two books are, what was skipped and why, until when it buys',()=>{const m=once('flat');A.equal(m.own,'○ NOT BOUGHT');A.deepEqual(m.waits.map(x=>x.name+' · '+x.side+' · '+x.text),['Pullback after a strong Nifty move · PUT · 25 points away',"Break of the first 45 minutes' range · CALL · 165 points away · PUT side done"]);A.equal(m.time,'Buys until 14:45');A.equal(m.skips.count,2);A.equal(m.skips.rows[0].why,'Price moved before the order');A.equal(m.skips.rows[0].head,'11:01 Opening range 25450 CALL');for(const i of [2,4,7])A.equal(m.tiles[i].sub,'after the buy');});
test('a signal shows the candidate’s score only when it is the same option',()=>{A.equal(once('signal').word,'TAKE');const m=ctl().step({...STATES.signal[0],strike:25450},STATES.signal[1]).m;A.equal(m.total,'–');});
test('one or two answers are shown without colour and are not remembered',()=>{const c=ctl();let r=c.step(...STATES.few,0);A.deepEqual([r.m.tone,r.m.word,r.line],['none','TOO FEW ANSWERS',null]);r=c.step(null,RIG.trade(),1);A.equal(r.m.total,'–');});
test('each view alone, neither, or a broken one: no error',()=>{A.equal(ctl().step(STATES.for[0],null).m.total,'+41');A.equal(ctl().step(null,null).m.fresh,'WAITING');A.equal(ctl().step(null,RIG.trade()).m.money.text,'+₹2,753');ctl().step({held:true},{status:'held'});ctl().step({},{status:'flat'});ctl().step({held:true,total:5,rows:[null]},{status:'held',strike:1,side:'CE',waits:[{}],skipped:[{}]});});
test('the bar: a Nifty stop or target is written, never placed on the option’s price scale; labels never overlap',()=>{let r=L.rail(STATES.index[1]);A.deepEqual([r.left,r.right],['STOP about 128.60 · NIFTY 25,495.8','TARGET NIFTY 25,312.6 · 51 points away']);A.ok(r.now>0&&r.now<100);r=L.rail(RIG.trade({stop:25610.5,target:25380}));A.equal(r.index,true);A.equal(r.left,'STOP NIFTY 25,610.5');A.ok(r.now>0&&r.now<100);const o=L.rail(STATES.split[1]);A.ok(Math.abs(o.now-100*(140.1-122.4)/(163.2-122.4))<1e-9);
  for(const t of [STATES.target[1],STATES.index[1],RIG.trade({floor:136.1}),RIG.trade({paid:122.5,floor:122.6})]){const q=L.rail(t),x=L.spread(q.marks,q.left,q.right,1200,8.6);for(let i=1;i<x.length;i++)A.ok(x[i]>=x[i-1]+q.marks[i-1].text.length*8.6);A.ok(x[0]>=q.left.length*8.6);}});
test('a raised floor is a trigger, shown at its own price once',()=>{const t=RIG.trade({src:'spot_orb45',paid:149.9,now:171.45,stop:167.76,stopKind:'floor',floor:167.76,best:186.4,target:null,targetNifty:25312.55,niftyToTarget:29,near:'stop'}),r=L.rail(t);A.deepEqual([r.left,r.marks.map(q=>q.text)],['',['PAID 149.90','FLOOR TRIGGER 167.76']]);A.ok(r.marks[0].at>5&&r.marks[0].at<r.marks[1].at&&r.marks[1].at<r.now&&r.now<100);
  const m=ctl().step(STATES.for[0],t).m;A.deepEqual([m.near,/floor trigger$/.test(m.say)],['lock',true]);A.equal(once('against').near,'stop');
  const q=L.rail({...t,stopKind:'nifty',stopEst:true,stopNifty:25380.4,stop:160.2,floor:155});A.deepEqual([q.left,q.marks.map(x=>x.text)],['',['PAID 149.90','STOP about 160.20 · NIFTY 25,380.4']]);});
test('a target that is a Nifty level: as much room above the price paid as down to the stop, so PAID keeps its place from the first second',()=>{for(const now of [150,150.5,148,158]){const r=L.rail(RIG.trade({paid:149.9,now,stop:135.5,best:Math.max(150,now),target:null,targetNifty:25312.55,niftyToTarget:60}));A.ok(Math.abs(r.marks[0].at-50)<.01,String(now));const x=L.spread(r.marks,r.left,r.right,1196,8.6);A.ok(Math.abs(x[0]+11*8.6/2-598)<8);}});
test('a flat quote guard cannot label the old candidate as best now',()=>{
  const [v,t]=STATES.flat,c=ctl();c.step(v,t,0);
  const q=c.step({...v,state:'paused',ageMs:12500},{...t,state:'paused'},12.5).m;
  A.equal(q.fresh,'PAUSED'); A.equal(q.lastScore,true); A.equal(q.lots,'last candidate');
  const next=c.step({...v,at:v.at+13},t,13).m;
  A.equal(next.lastScore,false); A.equal(next.lots,'best score now');
});
test('a stop just above paid is not a guaranteed after-fee profit or fill',()=>{
  const t=RIG.trade({paid:124.45,now:124.60,stop:124.48,stopKind:'floor',floor:124.48,near:'stop'});
  const {m}=ctl().step(STATES.for[0],t);
  A.equal(m.nearText,'◆ NEAR FLOOR · TRIGGER 124.48');
  A.doesNotMatch(m.nearText,/PROFIT LOCKED|SELLS AT/);
});
test('a signal for another strike than the best candidate: no number, no empty sum, no other side of something else',()=>{const m=ctl().step({...STATES.signal[0],strike:25450},STATES.signal[1]).m;A.deepEqual([m.total,m.plus,m.other.text],['–',null,'–']);A.equal(ctl().step(...STATES.signal).m.other.text,'▼ −31');});
test('what a screen reader hears has no figures of the score or the money and is the same from second to second',()=>{const c=ctl(),a=c.step(RIG.view(RIG.FOR,{at:T+1}),RIG.trade({netRs:100}),1).m.say,b=c.step(RIG.view(RIG.FOR.map(x=>x*.95),{at:T+2}),RIG.trade({netRs:-900,heldS:700}),2).m.say;A.equal(a,b);A.equal(a,'holding, Pullback after a strong Nifty move, 25500 PUT, hold');});

// 28 Dec · contract and purchase boundaries, score meaning and the held card.
const instrument='NIFTY|OPT|2026-12-29|25500|PE';
const heldAt=(s,x={})=>RIG.trade({at:T+s,heldS:s,instrument,...x});
const pair=(s,x={})=>({p:62.5,p_show:62.5,age:1,source:'held estimate',method:'summit_net_v1',basis:'pair',at:T+s,
  band:{n:80,won:50,days:18,low:51,high:73},...x});
const read=(s,changes={},view={})=>ctl().step({...RIG.view(RIG.FOR,{at:T+s}),...view},heldAt(s,changes),s).m;
test('first-minute book reference is historical, with no silent substitution of an entry race',()=>{
 const t=read(59,{chance:pair(59,{source:'entry reference',book_n:80,book_won:50,band:null}),entryRace:{target:28,stop:36}});
 A.match(t.odds.label,/book wins/); A.match(t.odds.why,/50 of 80/); A.match(t.hit.entry,/premium \+20% first 28% · stop first 36%/);
 A.equal(read(60,{entryRace:{target:25,stop:55}}).odds.value,'–');
});
test('observed win rates and uncertainty are independent from the total, including a genuine zero',()=>{
 const o=read(60,{chance:pair(60)}).odds; A.equal(o.value,'62.5%'); A.match(o.why,/50 of 80 won · 18 days · range 51–73%/);
 A.equal(read(64,{chance:pair(64,{p:0,p_show:0,band:{n:25,days:15,won:0,low:0,high:13}})}).odds.value,'0%');
});
test('no model fallback for insufficient evidence, explicit refusals, stale data, or an expired estimate',()=>{
 const q=(s,w,x={})=>read(s,{chance:w,...x}).odds;
 A.equal(q(1800,pair(1800)).value,'62.5%'); A.match(q(1801,pair(1801)).why,/30-minute/);
 A.equal(q(65,pair(65,{band:{n:26,days:14,won:20}})).value,'–');
 A.equal(q(65,pair(65,{source:'unavailable',p:null,p_show:null,model_p:92,reason:'Crossed quote'})).why,'Crossed quote');
 A.equal(q(120,pair(112)).value,'–'); A.equal(q(90,pair(90),{state:'paused'}).value,'–');
});
test('a dash, an exact zero and a small rounded contribution are different',()=>{
 const v=RIG.view([...RIG.FOR.slice(0,6),null,0,0],{at:T+60});
 v.rows[6].hint='No active flag';v.rows[7].hint='No clear edge';v.rows[8].value=-.001;
 const m=read(60,{},v); A.equal(m.tiles[6].hint,'No active flag');A.equal(m.tiles[7].hint,'No clear edge');
 A.match(m.tiles[7].say,/Neutral/);A.match(m.tiles[8].say,/rounded/); A.equal(m.plus-m.minus,+m.total);
});
test('material stock event follows a fresh matching purchase and expires independently',()=>{
 const stockEvent={at:T+88,ageMs:2000,validUntil:T+91,line:'HDFCBANK turned against PUT',tone:'against',kind:'change'};
 A.match(read(90,{},{stockEvent}).event.line,/HDFC/);A.equal(read(92,{},{stockEvent}).event,null);
 A.equal(read(90,{},{stockEvent,fill:T-1}).event,null);A.equal(read(90,{state:'paused'},{stockEvent}).event,null);
 A.equal(read(90,{},{stockEvent:{...stockEvent,at:T-1}}).event,null);
});
test('the first fresh score counts for extrema, even while the change baseline is settling',()=>{
 const c=ctl(), t=s=>heldAt(s,{premiumHigh:155,premiumLow:120});
 const a=c.step(RIG.view([.7,.7,null,.7,null,.7,.7,null,.7],{at:T+1}),t(1),1);
 A.equal(a.line.start,null); A.equal(a.m.range.high,70);
 c.step(RIG.view(Array(9).fill(-.4),{at:T+5}),t(5),5);
 const h=c.step(RIG.view(Array(9).fill(.98),{at:T+6,state:'paused'}),t(6),6);
 A.deepEqual([h.m.range.high,h.m.range.low],[70,-40]);A.notEqual(h.m.range.highAt,h.m.range.lowAt);
 const receipt={src:'apex_edge',key:instrument,t_in:T,t_out:T+9,side:'PE',strike:25500,at:'11:07:03'};
 const close=c.step(STATES.flat[0],RIG.flat({status:'sold',receipt}),9);
 A.equal(close.line,null);A.equal(close.m.status,'flat');A.equal(close.m.odds,null);
 A.match(close.m.lastRange,/Last trade/);A.deepEqual(close.m.range,h.m.range);
 c.k.save(); const other=ctl(c.store); A.deepEqual(other.step(null,RIG.flat({receipt}),10).m.range,h.m.range);
 A.equal(other.step(null,RIG.flat({receipt:{...receipt,src:'spot_orb45'}}),10).m.range,null);
 A.equal(other.step(null,heldAt(11,{fill:T+10}),11).m.range,null);
});
test('no older, pre-entry or previous purchase score is allowed into a new range',()=>{
 const c=ctl(),t=heldAt(2);
 A.equal(c.step(RIG.view(RIG.FOR,{at:T-.2}),t,2).m.range,null);
 A.equal(c.step({...RIG.view(RIG.FOR,{at:T+2}),fill:T-.2},t,2).m.range,null);
 const r=c.step(RIG.view(RIG.SPLIT,{at:T+2}),t,2);A.ok(r.m.range);
 A.equal(c.step(null,heldAt(3,{fill:T+.1}),3).m.range,null);
});
// 28 Dec · separate market support, quote coverage and mark-to-market P&L.
test('a full exit requires matching quantity and a live depth reading; stale marks cannot revive it',()=>{
 const q={net:2101,units:715,of:715,ageMs:3000,state:'live'};
 const check=(x={},t={})=>read(120,t,{sale:{...q,...x}}).cash;
 A.equal(check().text,'+₹2,101'); A.equal(check({net:0}).text,'₹0');
 // 28 Dec evening: healthy bids carry stamps 3 to 5 s old, so the figure stays to 6 s (a 3 s limit blanked it every six seconds)
 A.equal(check({ageMs:5900,state:'old'}).text,'+₹2,101');
 for(const x of [{ageMs:6001},{ageMs:null},{units:65},{of:780},{net:null}]) A.equal(check(x).text,'–');
 // and never more than the price now would leave after the charge of selling
 A.equal(read(120,{netRs:-4000},{sale:q,cost:{sell:320}}).cash.text,'−₹4,320');
 A.match(check({units:65}).tag,/65 of 715/);
 A.equal(check({},{state:'paused'}).text,'–');A.equal(check({},{ageMs:5000}).text,'–');
 A.equal(read(120,{}, {fill:T-1,sale:q}).cash.text,'–');
});
test('the retained-gain bar uses the marked peak and marked P&L and never a partial exit',()=>{
 const m=read(120,{netRs:2500,bestRs:10000,tradeBackRs:7500},{sale:{units:130,of:715,net:2200,ageMs:400}});
 A.equal(m.cash.fraction,.25);A.match(m.cash.lost,/7,500/);A.equal(m.cash.text,'–');
 A.equal(read(120,{netRs:-5,bestRs:80,tradeBackRs:85}).cash.fraction,0);
 // a best that never paid its costs is a loser, not a gain given back (the page leaves tradeBackRs empty)
 const small=read(120,{netRs:-1430,bestRs:150,tradeBackRs:null}).cash; A.equal(small.fraction,null); A.equal(small.lost,'');
 A.equal(read(120,{bestRs:null}).cash.fraction,null);
});
test('the risk line distinguishes a premium stop, index reference and missing price',()=>{
 A.match(read(90,{stop:127,now:135},{cost:{sell:300}}).brief.guard,/8.00 above stop/);
 const ix=read(90,{stopEst:true,stopNifty:25120,stop:122});
 A.match(ix.brief.guard,/Nifty stop 25,120/);A.doesNotMatch(ix.brief.guardMore,/estimated net/);
 A.match(read(90,{state:'paused'}).brief.guardMore,/unavailable/);
});
test('drivers show both sides, remove stale names, and never change the nine contributions',()=>{
 const d={at:T+85,validUntil:T+93,matched:10,scope:'top12',support:[{symbol:'AAA',points:.004}],oppose:[{symbol:'BBB',points:-.44}]};
 const m=read(90,{},{stockDrivers:d}); A.match(m.drivers.positive,/AAA \+<0.01/);A.match(m.drivers.negative,/BBB −0.44/);
 A.equal(m.total,read(90).total);A.match(m.drivers.coverage,/top 12/);
 A.ok(!read(94,{},{stockDrivers:d}).drivers);A.ok(!read(90,{},{fill:T-2,stockDrivers:d}).drivers);
});
test('same-minute attribution is withheld after a gap or a new purchase',()=>{
 const c=ctl(),scores=Array(9).fill(.45),last=scores.slice();last[1]=-.45;
 for(let i=0;i<60;i+=4) c.step(RIG.view(scores,{at:T+i}),heldAt(i),i);
 const changed=c.step(RIG.view(last,{at:T+60}),heldAt(60),60).m;
 A.match(changed.brief.headline,/down 10/);A.match(changed.brief.change,/Option forecast moved/);
 const no=c.step(RIG.view(last,{at:T+70}),heldAt(70),70).m;A.doesNotMatch(no.brief.headline,/in 1 min/);
 const next=c.step({...RIG.view(last,{at:T+71}),fill:T+71},heldAt(71,{fill:T+71}),71).m;A.doesNotMatch(next.brief.headline,/in 1 min/);
});
test('a replaced reading changes comparability, even when the number of votes stays equal',()=>{
 const c=ctl(),x=RIG.FOR.slice(); x[0]=null;
 for(let i=0;i<60;i+=4) c.step(RIG.view(x,{at:T+i}),heldAt(i),i);
 x[0]=1;x[1]=null;
 const sample=c.step(RIG.view(x,{at:T+60}),heldAt(60),60);
 A.match(sample.m.brief.change,/Different inputs/); A.equal(sample.line.back,null);
});
test('a reversal remains visible even after a full minute of price history',()=>{
 const c=ctl(),x=RIG.FOR.slice();
 for(let i=0;i<60;i+=4) c.step(RIG.view(x,{at:T+i}),heldAt(i),i);
 const stockEvent={symbol:'BANK',line:'BANK turned against PUT',tone:'against',kind:'change',at:T+60,validUntil:T+64,ageMs:0};
 const m=c.step({...RIG.view(x,{at:T+60}),stockEvent},heldAt(60),60).m;
 A.match(m.brief.headline,/BANK turned against/);A.match(m.brief.change,/unchanged over 1 min/);
});
test('after a sale the brief belongs to the current candidate, no current cash estimate or exit risk remains',()=>{
 const c=ctl();c.step(...STATES.for,0);const m=c.step(STATES.flat[0],RIG.flat({status:'sold'}),1).m;
 A.equal(m.cash,null);A.match(m.brief.headline,/Watching/);A.match(m.brief.guard,/books/);
 A.ok(!m.event && !m.drivers);
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' live-card cases');process.exit(bad?1:0);
