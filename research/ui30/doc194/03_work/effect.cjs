// The flat call at each recorded minute of 24 Dec, present code against the fix. Recorded readings, the page's own functions.
// "strict": exact strike, engine unchanged. "fix": the engine also publishes the near rows (taken from its own ledger).
const fs=require('fs'),R='D:/ApexOptions/',J=f=>fs.readFileSync(R+f,'utf8').trim().split('\n').map(JSON.parse);
const load=r=>{const w={};new Function('window',fs.readFileSync(r+'/apex/static/insight-model.js','utf8'))(w);return w.ApexEvidence;};
const O=load('D:/ApexOptions'),N=load(__dirname+'/copy'),day='2026-12-24';
const led=new Map();for(const d of J(`data/paper/forecasts_${day}.jsonl`)){if(d.role!=='sample')continue;const k=Math.floor(d.feature_cutoff_t),[s,side]=d.instrument.split('|');
  (led.get(k)||led.set(k,[]).get(k)).push({side,strike:+s,tag:'near',up:d.forecast.pT['300'],down:d.forecast.pA['300']});}
const T=[...led.keys()].sort((a,b)=>a-b);
const ev=[];require('fs').readFileSync(R+`data/evidence/${day}.jsonl`,'utf8').split('\n').forEach(l=>{if(!l)return;const m=/^\{"at":([\d.]+)/.exec(l);ev.push([+m[1],l]);});
let c={minutes:0,otherStrike:0,had:0,strictHas:0,fixHas:0,badgeStrict:0,badgeFix:0,toNoneStrict:0,toNoneFix:0},shift=[],moves={};
for(const r of J(`data/paper/readings_${day}.jsonl`)){
  let e=null;for(const x of ev){if(x[0]<=r.ts+.5)e=x;else break;}
  if(!e||r.ts-e[0]>3)continue;e=JSON.parse(e[1]);if(e.trade||e.halted||r.held)continue;
  const near=led.get(T.filter(t=>t<=r.ts&&r.ts-t<=35).at(-1))||[];
  const [k]=e.contract,a={side:'CE',strike:k,net:e.reading[0],coverage:e.reading[1]};
  const rows=['CE','PE'].filter(s=>r.forecast?.[s]).map(s=>({side:s,tag:'exe',...r.forecast[s]}));
  const s=near=>({now:day+' '+r.t,w0:r.expiry,pos:null,mode:'live',published_s:r.ts,forecast:{expiry:r.expiry,t:r.ts,rows,near},voice:{now:r.now}});
  const x={side:r.watch&&{ok:true,day,made:r.ts,calls:r.watch.CE,puts:r.watch.PE},
    hold:r.premium&&{ok:true,day,events:['CE','PE'].flatMap(s=>r.premium[s]?[{active:true,side:s}]:[])},
    lab:r.lab?{plain:{rows:[{k:'way',text:String(r.lab.text??r.lab)}]}}:null};
  const o=O.callTotal(s([]),a,x),p=N.callTotal(s([]),a,x),q=N.callTotal(s(near),a,x),f=c=>c.rows.find(r=>r.id==='forecast').x;
  c.minutes++;if(f(o)!=null){c.had++;if(rows.find(r=>r.side==='CE').strike!==k)c.otherStrike++;}
  if(f(p)!=null)c.strictHas++;if(f(q)!=null)c.fixHas++;
  if(o.badge!==p.badge){c.badgeStrict++;if(p.bucket==='none')c.toNoneStrict++;}
  if(o.badge!==q.badge){c.badgeFix++;if(q.bucket==='none')c.toNoneFix++;moves[r.t+' '+o.badge+' '+Math.round(o.total)+' > '+q.badge+' '+Math.round(q.total)]=1;}
  if(o.total!=null&&q.total!=null)shift.push(Math.abs(o.total-q.total));
}
shift.sort((a,b)=>a-b);console.log(c,'total moved: median',shift[shift.length>>1]?.toFixed(1),'max',shift.at(-1)?.toFixed(1));console.log(Object.keys(moves));
