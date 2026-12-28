// docs/187 item 8: how often the LIVE score showed a number on a recorded day, before and after the
// 24 Dec changes (sweep size test, 5-second hold). Read-only over data/evidence/<day>.jsonl. Not a test:
//   node tests/live187_flicker_measure.cjs data/evidence/2026-12-23.jsonl [untilEpochSeconds]
// "After" is recomputed from what each row recorded, not by re-running the day:
//   essential' = the row's own essential, OR (covered >= 75, queue row has quality, the held/selected contract's own
//   10-second change was read (own_response not null) and a valid top bid of one unit or more existed (top_units)).
// The own-change and top-bid fields are in `votes`, which a row carries every second while a trade is held and
// every fifth second while flat. Flat seconds without votes are counted under "not recomputable" and shown as before.
'use strict';
const fs=require('fs'),readline=require('readline');
const file=process.argv[2],until=Number(process.argv[3])||Infinity;
if(!file){console.error('usage: node tests/live187_flicker_measure.cjs <day.jsonl> [until]');process.exit(2);}
const HOLD=5;
const seg=()=>({n:0,before:0,after:0,held:0,swB:0,swA:0,swH:0,lastB:null,lastA:null,lastH:null,runsB:[],run:0,noVotes:0,
  why:{top:0,cover:0,queue:0,own:0,other:0}});
const all={held:seg(),flatVotes:seg(),flatAll:seg(),every:seg()};
const sellers={quiet:0,nodata:0,points:0,n:0};
let keep=null,lastSec=null;
function add(g,b,a,h){
  g.n++; if(b)g.before++; if(a)g.after++; if(h)g.held++;
  if(g.lastB!==null&&g.lastB!==b)g.swB++; if(g.lastA!==null&&g.lastA!==a)g.swA++; if(g.lastH!==null&&g.lastH!==h)g.swH++;
  if(b)g.run++; else if(g.run){g.runsB.push(g.run);g.run=0;}
  g.lastB=b;g.lastA=a;g.lastH=h;
}
const rl=readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity});
rl.on('line',line=>{
  if(!line)return;
  let r;try{r=JSON.parse(line);}catch{return;}
  if(!Array.isArray(r.reading)||!Array.isArray(r.detail)||r.detail.length!==6||!(r.at<=until))return;
  const sec=Math.floor(r.at); if(sec===lastSec)return; lastSec=sec;      // one row a second
  if(r.halted)return;                                                    // paused seconds show no panel at all
  const [net,cov,score,,essential]=r.reading, before=score!=null;
  const v=Array.isArray(r.votes)?r.votes[2]:null, queue=r.detail[2][1]>0;
  let after=before, recomputable=!!v;
  if(!before&&v){
    const own=v.own_response!=null, top=Number.isSafeInteger(v.top_units)&&v.top_units>=1, qty=Number.isSafeInteger(v.qty)&&v.qty>0;
    after=cov>=75&&queue&&own&&top&&qty;
  }
  const key=JSON.stringify([r.contract?.[0],r.contract?.[1],r.trade?.[0]??null,r.trade?.[1]??null]);
  let shown=after;
  if(after)keep={key,at:r.at};
  else if(keep&&keep.key===key&&r.at-keep.at<=HOLD)shown=true; else keep=null;
  const g=r.trade?all.held:(v?all.flatVotes:null);
  if(g){
    add(g,before,after,shown);
    if(!before){
      const top=v&&Number.isSafeInteger(v.top_units)&&v.top_units>=1;
      if(cov<75)g.why.cover++; else if(!queue)g.why.queue++; else if(v&&v.own_response==null)g.why.own++;
      else if(top&&!v.size_test_top_only)g.why.top++; else g.why.other++;
    }
  }
  if(!r.trade){ add(all.flatAll,before,recomputable?after:before,recomputable?shown:(before||shown)); if(!recomputable)all.flatAll.noVotes++; }
  add(all.every,before,recomputable?after:before,recomputable?shown:(before||shown));
  const s=r.detail[5]; sellers.n++;
  if(!(s[1]>0))sellers.nodata++; else if(!Number((s[2]??0).toFixed(2)))sellers.quiet++; else sellers.points++;
});
rl.on('close',()=>{
  const pct=(a,n)=>n?(100*a/n).toFixed(1)+' %':'—';
  const med=a=>{if(!a.length)return 0;const b=[...a].sort((x,y)=>x-y);return b[Math.floor(b.length/2)];};
  const show=(name,g)=>{ if(g.run)g.runsB.push(g.run);
    console.log(name+': '+g.n+' seconds'+(g.noVotes?' ('+g.noVotes+' not recomputable, left as before)':''));
    console.log('  before            number in '+g.before+' ('+pct(g.before,g.n)+') · on/off switches '+g.swB+' · typical shown run '+med(g.runsB)+' s');
    console.log('  sweep size test   number in '+g.after+' ('+pct(g.after,g.n)+') · on/off switches '+g.swA);
    console.log('  sweep + 5 s hold  number in '+g.held+' ('+pct(g.held,g.n)+') · on/off switches '+g.swH);
    if(g.why.top+g.why.cover+g.why.queue+g.why.own+g.why.other)console.log('  withheld before, by first cause: top bid short '+g.why.top+' · under 75 covered '+g.why.cover+' · no queue reading '+g.why.queue+' · own 10 s change unread '+g.why.own+' · other '+g.why.other);
  };
  show('WHILE A TRADE WAS HELD (every second recomputed)',all.held);
  show('FLAT, seconds that carry the vote detail (every fifth second)',all.flatVotes);
  show('FLAT, every second',all.flatAll);
  show('ALL unpaused seconds',all.every);
  console.log('SELLER PRESSURE over '+sellers.n+' unpaused seconds: quiet '+sellers.quiet+' ('+pct(sellers.quiet,sellers.n)+') · no data '+sellers.nodata+' ('+pct(sellers.nodata,sellers.n)+') · points '+sellers.points+' ('+pct(sellers.points,sellers.n)+')');
});
