// The unchanged recorder and mine, in one process, on the same recorded publications, taking turns to go first.
//   node pair.mjs FILE.lines FROM TO [futures.json]        publications FROM..TO of prep.mjs's file; disk in memory; the clock is the publication's own
// futures.json: another day's futures packets by second of the day, laid over the recorded ones (see fut23.py)
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {EventEmitter} from 'node:events';import {lines} from './lines.mjs';
const require=createRequire(import.meta.url),here=path.dirname(process.argv[1]),[file,FROM,TO,graft]=process.argv.slice(2);
const G=graft?JSON.parse(fs.readFileSync(graft,'utf8')):null;
let clock=0;const RealDate=Date;
globalThis.Date=class extends RealDate{constructor(...a){a.length?super(...a):super(clock);}static now(){return Math.floor(clock);}};
function make(name){
  const apex=path.join(here,name,'apex'),o={name,stored:new Map(),log:'',bytes:0,rows:[],pipe:new EventEmitter(),ms:[],err:[]};
  const fake={statSync(p){return p.endsWith('.jsonl')?{size:o.bytes}:{size:o.stored.has(p)?1000:Infinity,mtimeMs:o.stored.has(p)?o.stored.get(p).m:NaN};},
    readFileSync:p=>o.stored.get(p).x,writeFileSync:(p,d)=>o.stored.set(p,{x:d,m:clock}),
    appendFileSync:(p,d)=>{o.bytes+=Buffer.byteLength(d);o.rows.push(d);},renameSync:(p,to)=>{o.stored.set(to,o.stored.get(p));o.stored.delete(p);},unlinkSync:p=>o.stored.delete(p)};
  const m={exports:{}},load=id=>id==='node:fs'?fake:id==='node:readline'?{createInterface:()=>o.pipe}:id==='node:path'?path:(delete require.cache[require.resolve(id)],require(id));
  globalThis.global=globalThis;
  new Function('require','module','__dirname','process',fs.readFileSync(path.join(apex,'session_evidence.cjs'),'utf8'))(load,m,apex,
    {pid:1,version:'v',env:{APEX_OBSERVER_NS:'1'},stderr:{write:x=>(o.err.push(x),true)},cpuUsage:process.cpuUsage,memoryUsage:process.memoryUsage,hrtime:process.hrtime});
  m.exports.main('d','d','_1',null);o.win=globalThis.window;
  return o;
}
const A=make('before'),B=make('after'),kind=[],cpu=[0,0],t00=performance.now();let seq=0,n=0,k=0,head=null;
for(const l of lines(file)){
  if(!head){head=JSON.parse(l);continue;}
  const h=head;head=null;
  for(const k in h.f)for(const o of [A,B])o.stored.set(path.join('d',k+'_1.json'),{x:h.f[k],m:h.t});   // side files carry over a skipped part
  const i=k++;if(i<+FROM)continue;if(i>=+TO)break;
  let raw=l;
  if(G){
    const sec=Math.floor(h.t)-Date.parse(h.now.slice(0,10)+'T00:00:00+05:30')/1000,g=G.at[2*(sec-G.from)+(h.t%1>=.5?1:0)];
    if(!g)continue;
    const [ltp,hi,lo,prev,ttq,ago,age]=g;                       // ago: publication minus exchange stamp on that day
    raw=l.slice(0,-1)+','+JSON.stringify({fut_ltp:ltp,fut_hi:hi,fut_lo:lo,fut_prev:prev,fut_age:age,fut_trade_stamp_s:Math.round(h.t-ago),fut_trade_age_s:ago<0?null:ago,fut_book:{ttq}}).slice(1);
  }
  clock=(h.t+.16)*1000;const line=(seq+=2)+'\t'+raw;kind.push(h.held?'held':'flat');
  for(const o of n++%2?[A,B]:[B,A]){
    globalThis.window=o.win;const c=process.threadCpuUsage?.(),t=process.hrtime.bigint();
    o.pipe.emit('line',line);o.ms.push(Number(process.hrtime.bigint()-t)/1e6);
    if(c&&n>60){const e=process.threadCpuUsage(c);cpu[o===A?0:1]+=(e.user+e.system)/1000;}
  }
}
const q=(a,p)=>{a=[...a].sort((x,y)=>x-y);return +a[Math.min(a.length-1,Math.floor(p*a.length))].toFixed(2);},mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
const W=60,a=A.ms.slice(W),b=B.ms.slice(W),d=a.map((x,i)=>b[i]-x);
for(const [k,x] of [['before',a],['after',b]])console.log(k.padEnd(7),'ms a publication: median',q(x,.5),'mean',mean(x).toFixed(2),'95th',q(x,.95),'worst',q(x,1));
const trim=d.slice().sort((x,y)=>x-y).slice(Math.floor(d.length*.1),Math.ceil(d.length*.9));
console.log('same publication, after minus before: median',q(d,.5),'middle 80 % mean',mean(trim).toFixed(3),'| publications',n,'after',W,'to warm up, held',kind.filter(k=>k==='held').length);
const strip=o=>{const {resets,resetSums,...x}=JSON.parse(o);return JSON.stringify(x);};
const same=A.rows.length===B.rows.length&&A.rows.every((r,i)=>r.trim()===strip(B.rows[i])||JSON.stringify(JSON.parse(r))===strip(B.rows[i]));
const snap=o=>{const j=JSON.parse(String(o.stored.get(path.join('d','current.json')).x));delete j.health.bytes;return JSON.stringify(j);};
console.log('processor time a publication',cpu.map(x=>(x/(n-60)).toFixed(2)).join(' -> '),'ms | whole run',((performance.now()-t00)/1000).toFixed(0)+' s');
console.log('rows',A.rows.length,B.rows.length,'the same apart from the new fields:',same,'| last snapshot the same:',snap(A)===snap(B));
console.log('bytes',A.bytes,'->',B.bytes,'+'+(B.bytes-A.bytes),'= +'+(100*(B.bytes/A.bytes-1)).toFixed(2)+' %','a row',Math.round(A.bytes/A.rows.length),'->',Math.round(B.bytes/B.rows.length));
const R=B.rows.map(x=>JSON.parse(x)),E=R.flatMap(x=>x.resets||[]),S=R.flatMap(x=>x.resetSums||[]);
console.log('entries',E.length,'bytes each',Math.round(mean(E.map(e=>JSON.stringify(e).length))),'| sums',S.length,'bytes each',S.length?Math.round(mean(S.map(e=>JSON.stringify(e).length))):0);
for(const x of S)console.log(JSON.stringify(x));
for(const e of E.filter(e=>process.env.ALL||e.chart==='FUT').slice(0,process.env.ALL?40:6))console.log(JSON.stringify(e));
if(process.env.OUT)fs.writeFileSync(process.env.OUT,B.rows.join(''));
if(A.err.length+B.err.length)console.log('notes',[...new Set([...A.err,...B.err])].filter(x=>/fail|fault|record/.test(x)).slice(0,4));
