// My own situations for the calculator. Expected values come from the account's file and from plain arithmetic, not from the calculator's text.
import fs from 'node:fs';import {feed,clock,hms} from './feed.mjs';import {expected} from '../oracle.mjs';
const paper=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades,bad=[];let n=0;
const ok=(what,got,want,by=0)=>{n++;const same=typeof want==='number'&&typeof got==='number'?Math.abs(got-want)<=by+1e-9:JSON.stringify(got)===JSON.stringify(want);if(!same)bad.push(`${what}: got ${JSON.stringify(got)} want ${JSON.stringify(want)}`);};
const near=(name,a,b)=>[...feed(name,hms(a),hms(b))],at=(rows,t)=>rows.filter(r=>r.t<=t).at(-1),v=(e,k)=>e.fields[k].value,st=(e,k)=>e.fields[k].state;
const T={apex:paper[0],orb:paper[1],loss:paper[2],ce:paper[3]},fee=x=>1.18*(20*Math.ceil(x.q/1755)+.0003563*x.q*x.p)+.00003*x.q*x.p;   // with the stamp duty on a purchase
const keep={};
for(const [name,t] of Object.entries(T)){
  const rows=near(name,clock(t.t_in-12),clock(t.t_in+66)),i=rows.findIndex(r=>r.s.pos),first=rows[i];const q=t.qty;let m=null;if(!first)console.log(name,'purchase is not on the tape');else{
  // pending
  const pend=rows.filter(r=>!r.s.pos&&r.s.pos_pending).at(-1);if(pend){const e=expected(pend.s,pend.files,pend.t*1000,null);ok(name+' pending status',v(e,'status'),'pending');ok(name+' pending strike',v(e,'strike'),t.strike);ok(name+' pending side',v(e,'side'),t.rr==='CE'?'CALL':'PUT');
    for(const k of ['netRs','netPct','bestRs','total','word','heldS','leavesInS','moneyIn','units','floor','stop','saleNet'])ok(`${name} pending ${k}`,v(e,k),null);ok(name+' pending has no OLD or LIVE money',['NOT NOW','WAITING'].includes(st(e,'netRs')),true);}else console.log(name,'has no pending publication on the tape');
  // just bought
  m=pend?expected(pend.s,pend.files,pend.t*1000,null).memory:null;let e=expected(first.s,first.files,first.t*1000,m);const p=first.s.pos;
  ok(name+' first: paid',v(e,'paid'),t.fill_entry,1e-6);ok(name+' first: units',v(e,'units'),q);ok(name+' first: lots',v(e,'lots'),q/65);ok(name+' first: money in',v(e,'moneyIn'),t.fill_entry*q+t.buy_fee,.01);ok(name+' first: buying charge',t.buy_fee,fee({q,p:t.fill_entry}),.01);
  ok(name+' first: net',v(e,'netRs'),(p.last-t.fill_entry)*q-t.buy_fee,.01);ok(name+' first: strike',v(e,'strike'),t.strike);ok(name+' first: side',v(e,'side'),t.rr==='CE'?'CALL':'PUT');ok(name+' first: since purchase',v(e,'sincePurchase'),0);ok(name+' first: at purchase is the total',v(e,'atPurchase'),v(e,'total'));ok(name+' first: no last minute',v(e,'moveMinute'),null);
  ok(name+' first: word at once',v(e,'word'),v(e,'total')>=20?'HOLD':v(e,'total')<=-20?'AGAINST':'SPLIT');ok(name+' first: held under 2 s',v(e,'heldS')<2,true);
  const t0=v(e,'total');m=e.memory;for(const r of rows.slice(i+1)){if(r.t%1)continue;e=expected(r.s,r.files,r.t*1000,m);m=e.memory;}
  ok(name+' after a minute: purchase mark stays',v(e,'atPurchase'),t0);ok(name+' after a minute: last minute is there',v(e,'moveMinute')!==null,true);}
  // sold
  const end=near(name,clock(t.t_out-70),clock(Math.min(t.t_out+62,hms({apex:'09:46:20',orb:'10:27:30',loss:'11:12:30',ce:'12:16:50'}[name])))),sold=end.find(r=>!r.s.pos&&r.t>=t.t_out);if(!sold){console.log(name,'sale is not on the tape');continue;}
  m=null;let lastHeld=null;for(const r of end){if(r===sold)break;if(r.t%1||!r.s.pos)continue;lastHeld=expected(r.s,r.files,r.t*1000,m);m=lastHeld.memory;}
  const booked=paper.filter(x=>x.t_out<=t.t_out).reduce((a,x)=>a+x.net_rs,0),texts=new Set();
  for(const late of [0,1,59,61,600,7200]){const x=structuredClone(sold.s),now=sold.t+late;x.published_s=now;x.now='2026-12-24 '+clock(now);const g=expected(x,sold.files,now*1000,m);ok(`${name} sold +${late}: status`,v(g,'status'),'sold');ok(`${name} sold +${late}: net`,v(g,'netRs'),t.net_rs,.005);ok(`${name} sold +${late}: state`,st(g,'netRs'),'FINAL');ok(`${name} sold +${late}: percent`,v(g,'netPct'),100*t.net_rs/(t.fill_entry*q),1e-6);
    ok(`${name} sold +${late}: today`,v(g,'todayRs'),booked,.011);ok(`${name} sold +${late}: no live word`,v(g,'word')===null||st(g,'word')==='FINAL'||st(g,'word')==='NOT NOW',true);ok(`${name} sold +${late}: held`,v(g,'heldS'),t.t_out-t.t_in,1);texts.add(g.trade.receipt?.text);}
  ok(name+' sold: one receipt text',texts.size,1);console.log(name,[...texts][0],'| last word before the sale',lastHeld?.fields.word.value,lastHeld?.fields.printed.value);
  keep[name]={sold,first:first??end.find(r=>r.s.pos),t,m,last:end.filter(r=>r.s.pos).at(-1)};
}
// a new trade straight after a sale: another contract, and the same contract again
{const {sold,m,first}=keep.orb,other=keep.ce;
  for(const [label,pos] of [['another contract',{...first.s.pos,strike:25400,rr:'CE',key:'NIFTY|OPT|2026-12-29|25400|CE',t_in:sold.t+1,src:'apex_edge',max_hold_s:1800,fill_entry:100,last:101,buy_fee:50,qty:65,lots:1,best_prem:101,lock_armed:false}],['the same contract',{...first.s.pos,t_in:sold.t+1,fill_entry:167,last:168,buy_fee:80,best_prem:168,lock_armed:false}]]){
    const x={...sold.s,pos,published_s:sold.t+1.5},e=expected(x,sold.files,(sold.t+1.5)*1000,m);ok(label+': held',v(e,'status'),'held');ok(label+': net',v(e,'netRs'),(pos.last-pos.fill_entry)*pos.qty-pos.buy_fee,1e-6);ok(label+': no floor carried',v(e,'floor'),null);ok(label+': best',v(e,'bestRs'),(pos.best_prem-pos.fill_entry)*pos.qty-pos.buy_fee,1e-6);
    ok(label+': purchase mark is new',v(e,'atPurchase'),v(e,'total'));ok(label+': held 0.5 s',v(e,'heldS'),.5,1e-3);ok(label+': old trade files not used',e.rows.find(r=>r.id==='books').value,null);if(label==='another contract')ok(label+': leaves in',v(e,'leavesInS'),1799.5,1e-2);const sl=v(e,'saleNet');ok(label+': sale line not the old one',sl===null||Math.abs(sl-13338)>500,true);}}
// age of the data
{const {last}=keep.ce,s=last.s,m=expected(s,last.files,last.t*1000,null).memory,base=expected(s,last.files,last.t*1000,null);for(const [age,state,word] of [[0,'LIVE',true],[2,'LIVE',true],[61,'OLD',false],[600,'OLD',false]]){const e=expected(s,last.files,(last.t+age)*1000,m);ok(`data ${age} s old: money stays`,v(e,'netRs'),v(base,'netRs'));ok(`data ${age} s old: state`,st(e,'netRs'),state);ok(`data ${age} s old: word shown`,v(e,'word')!==null&&st(e,'word')!=='OLD',word);ok(`data ${age} s old: total stays`,v(e,'total'),v(base,'total'),1e-6);}}
// an expiry-day position: exit by the clock, and nothing of the score changes when every file names the same expiry
{const D='2026-12-24',{first,t}=keep.ce,r=first,sw=f=>f&&({...f,expiry:D}),key=t.key.replace('2026-12-29',D),s={...r.s,w0:D,forecast:sw(r.s.forecast),pos:{...r.s.pos,expiry:D,key}},own=f=>f&&JSON.parse(JSON.stringify(f).replaceAll('2026-12-29',D)),files={...r.files,agree:own(r.files.agree),trade_card:own(r.files.trade_card),side_watch:sw(r.files.side_watch),premium_hold:sw(r.files.premium_hold)};
  const a=expected(r.s,r.files,r.t*1000,null),b=expected(s,files,r.t*1000,null);ok('expiry day: same net',v(b,'netRs'),v(a,'netRs'));ok('expiry day: same total',v(b,'total'),v(a,'total'),1e-6);console.log('expiry-day total',v(b,'total'),'ordinary',v(a,'total'));
  const late=hms('14:50:00'),x={...s,now:D+' 14:50:00',published_s:late,pos:{...s.pos,t_in:hms('14:41:22')}},e=expected(x,files,late*1000,null);ok('expiry day 14:50: leaves in',v(e,'leavesInS'),600);ok('expiry day: buys until',v(e,'buysUntil'),'14:45');
  const flat={...x,pos:null,trades:[],phase:'CTS'};ok('expiry day 14:50, flat: both books finished',expected(flat,files,late*1000,null).trade.waits.map(w=>w.kind),['done','done']);}
// only the other side has a forecast; a card of another trade; a closed market
{const {last,t}=keep.ce,s=last.s,rows=s.forecast.rows.filter(x=>x.side!==t.rr),e=expected({...s,forecast:{...s.forecast,rows,near:[]}},last.files,last.t*1000,null);ok('only the other side has a forecast: no answer',e.rows.find(r=>r.id==='forecast').value,null);
  const z=keep.ce.sold,c=expected({...z.s,phase:'CLOSED'},z.files,(z.t+15000)*1000,null);ok('closed: status',v(c,'status'),'closed');ok('closed: no total',v(c,'total'),null);ok('closed: no word',v(c,'word'),null);ok('closed: day result',v(c,'todayRs'),paper.reduce((a,x)=>a+x.net_rs,0),.011);}
console.log(n,'checks,',bad.length,'differences');for(const b of bad.slice(0,40))console.log('  ',b);
