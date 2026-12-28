'use strict';
// Doc 195, agent 21: the row "IF NIFTY -40 -20 0 +20 +40" in the Forecast fold. No browser, no server, no engine.
//   node tests/if_nifty_195.cjs      (if_nifty_195.json: 60 real moments of December, contract and Greeks as recorded, answers worked out apart in Python)
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const S=path.join(__dirname,'..','apex','static'),SLICE=1755;
let n=0,bad=0;const test=(s,f)=>{n++;try{f();console.log('ok  ',s);}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,3).join(' | '));}};
const ROWS=JSON.parse(fs.readFileSync(path.join(__dirname,'if_nifty_195.json'),'utf8')),TR=JSON.parse(fs.readFileSync(path.join(__dirname,'even_price_195.json'),'utf8'));
// the page itself, with the fake document of live187_panel.cjs; the row comes from the file the browser loads
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),log=console.log;console.log=()=>{};
const {page,memory,data,pos,heldState,sideFiles}=new Function('require','__dirname',js.slice(0,js.indexOf("test('fold closed: word"))+';return {page,memory,data,pos,heldState,sideFiles}')(require,__dirname);console.log=log;
const R=page(memory(),false).w.ApexIfNifty;
const buyFee=(q,px)=>1.18*(20*Math.ceil(q/SLICE)+px*q*.0003563)+px*q*.00003;
const at=(day,hm)=>Date.parse(day+'T'+hm+':00+05:30')/1000;
const state=(r,hm='10:30')=>({now:r.day+'T'+hm+':00',w0:r.expiry?r.day:'2026-12-31',published_s:at(r.day,hm),greek_age_s:.4,expiry_close:'15:30',fo_close:'15:45',slice_limit:SLICE});
const hero=r=>({strike:r.strike,rr:r.rr,bid:r.bid,ask:r.ask,age_s:.3,delta:r.delta,gamma:r.gamma,theta:r.theta,vega:r.vega,iv:r.iv});
const fill=(px,q,o={})=>({qty:q,entry:px,true_fill:true,fill_entry:px,buy_fee:buyFee(q,px),fill_in:'sweep',...o});
const row=(r,o={},s)=>R.row(s||state(r),{...hero(r),...o},fill(r.ask,r.qty));

test('sixty recorded moments: the five option prices are those worked out apart in Python, to the paisa',()=>{let seen=0,capped=0;for(const r of ROWS){const v=row(r);A.equal(v.why,null,String(v.why));
  A.deepEqual(Array.from(v.cells,c=>c.x),[-40,-20,0,20,40]);for(const c of v.cells){const end=r.delta+r.gamma*1.12*c.x;if(Math.abs(end)>1||end*r.delta<0){capped++;continue;}seen++;A.ok(Math.abs(c.px-Math.max(.05,r.bid+r.want[c.x]))<=.0101,r.day+' '+c.x+' '+c.px+' '+(r.bid+r.want[c.x]));}}
  console.log('      '+seen+' prices compared, '+capped+' where the delta is held at its limit');A.ok(seen>=250);});
test('Nifty still for ten minutes: the engine’s decay on an ordinary day, its calendar share on the expiry day',()=>{const e=ROWS.find(r=>r.expiry),o=ROWS.find(r=>!r.expiry);A.ok(e&&o);
  A.ok(Math.abs(row(o).cells[2].px-o.bid-10*o.theta)<.006);A.ok(Math.abs(row(e).cells[2].px-e.bid-10*e.theta*375/1440)<.006);
  A.ok(row({...e,expiry:false}).cells[2].px<row(e).cells[2].px-1);});
test('the money is the account’s own: with nothing moving and no decay it is the booked result of the eight sales, to the paisa',()=>{for(const t of TR){const r=ROWS[0];
  const v=R.row(state(r),{...hero(r),bid:t.sold,ask:t.sold+.05,theta:0},fill(t.paid,t.qty,{buy_fee:t.buyFee,fill_in:t.fillIn}));A.ok(Math.abs(v.cells[2].net-t.booked)<=.011,t.when+' '+v.cells[2].net+' '+t.booked);}});
test('a call gains when Nifty rises, a put when it falls; the band is 5 rupees a unit, 6.5 for 40 points',()=>{for(const r of ROWS){const c=row(r).cells,d=r.rr==='CE'?1:-1;for(let i=1;i<5;i++)A.ok((c[i].net-c[i-1].net)*d>0);A.deepEqual(Array.from(c,x=>x.band/r.qty),[6.5,5,5,5,6.5]);}});
test('nothing is invented: no Greeks, old Greeks, no price paid, under ten minutes left',()=>{const r=ROWS.find(x=>x.expiry),none=v=>{A.equal(v.cells,null);A.ok(v.why);A.ok(R.html(v).split(/\s+/).length<=11,R.html(v));};
  none(row(r,{delta:null}));none(row(r,{},{...state(r),greek_age_s:9}));none(row(r,{age_s:8}));none(row(r,{},state(r,'15:21')));none(R.row(state(r),hero(r),{qty:r.qty,entry:100,true_fill:true}));none(R.row(state(r),hero(r),{qty:r.qty,entry:100}));none(R.row(state(r),hero(r),fill(r.ask,r.qty,{fill_in:'ltp'})));none(R.row(state(r),undefined,fill(r.ask,r.qty)));
  A.ok(row(r,{},state(r,'15:19')).cells);A.equal(R.html(null),'');});
test('where the stop or the target sells first the chip says so',()=>{const r=ROWS.find(x=>x.rr==='CE'&&!x.expiry),v=R.row(state(r),hero(r),fill(r.ask,r.qty),r.bid-12,r.bid+12),f=Array.from(v.cells,c=>c.first);A.equal(f[0],'stop');A.equal(f[2],null);A.equal(f[4],'target');
  const h=R.html(v);A.match(h,/stop first/);A.match(h,/target first/);});
test('the row: five chips, steps of 500 rupees, minus sign, no more than twelve words outside the chips',()=>{for(const r of ROWS){const h=R.html(row(r));A.equal((h.match(/lab-chip/g)||[]).length,5);A.doesNotMatch(h,/NaN|undefined|null|Infinity|e\+/);
  for(const m of h.matchAll(/<b>([^<]*)<\/b>/g))A.match(m[1],/^([+−]₹([\d,]*500|[\d,]+000)|₹0)$/);A.ok(h.replace(/<span[\s\S]*<\/span>/,'').replace(/<[^>]*>/g,'').trim().split(/\s+/).length<=12);}});

// the publication in, the box out
function held(clock,o={}){const s=heldState();s.heroes=data(102,pos).heroes;const t=TR[0];Object.assign(s.pos,{qty:t.qty,true_fill:true,fill_entry:100.5,buy_fee:buyFee(t.qty,100.5),fill_in:'sweep',t_in:s.published_s-60});s.slice_limit=SLICE;s.greek_age_s=.5;s.published_s+=clock;
  const k=s.now.slice(0,11)+new Date((s.published_s+19800)*1000).toISOString().slice(11,19);s.now=k;Object.assign(s.heroes.find(h=>h.rr===s.pos.rr&&h.strike===s.pos.strike),{bid:99.95,ask:100,age_s:.3,delta:.55,gamma:.0012,theta:-.06,vega:11,iv:11},o);return s;}
test('on the page: five chips while the account holds, nothing at all when it does not',()=>{const q=page(memory(),false);q.w.apexPanelData=sideFiles();q.w.ApexInsights.update(held(0));const h=q.get('labif').innerHTML;A.equal((h.match(/lab-chip/g)||[]).length,5,h);
  q.w.ApexInsights.update(data(104));A.equal(q.get('labif').innerHTML,'');});
test('on the page: redrawn every five seconds; a gap of a moment keeps the row, a longer one says it is waiting',()=>{const q=page(memory(),false);q.w.apexPanelData=sideFiles();q.w.ApexInsights.update(held(0));const h=q.get('labif').innerHTML;A.match(h,/lab-chip/);
  q.w.ApexInsights.update(held(3,{bid:104,ask:104.05}));A.equal(q.get('labif').innerHTML,h);q.w.ApexInsights.update(held(6,{bid:104,ask:104.05}));const h2=q.get('labif').innerHTML;A.notEqual(h2,h);
  q.w.ApexInsights.update(held(14,{delta:null}));A.equal(q.get('labif').innerHTML,h2);q.w.ApexInsights.update(held(20,{delta:null}));A.match(q.get('labif').innerHTML,/waiting for fresh prices/);});
console.log(n-bad+' of '+n);process.exitCode=bad?1:0;
