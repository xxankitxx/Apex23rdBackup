// Present reader against patched reader over the rig's recorded 24 Dec trades (side files as rebuilt on the tape; six-row
// figure = the observer's own recorded one of that second; the lab reading = the recorded minute line).
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {createRequire} from 'node:module';import {patch} from '../../rig/patch.mjs';
const R='D:/ApexOptions/',req=createRequire(import.meta.url);
function load(dir){globalThis.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model']){const p=dir+'/insight-'+n+'.js';delete req.cache[req.resolve(p)];req(p);}return window.ApexEvidence;}
const OLD=load(R+'apex/static'),NEW=load(R+'research/ui30/doc194/04_work/copy/apex/static');
const ev=new Map();for(const l of fs.readFileSync(R+'data/evidence/2026-12-24.jsonl','utf8').split('\n'))if(l.includes('"reading"')){const at=+/"at":([\d.]+)/.exec(l)?.[1];const m=/"reading":\[([^,]+),([^,]+),/.exec(l);if(m)ev.set(Math.floor(at),[+m[1],+m[2]]);}
const labs={};for(const l of fs.readFileSync(R+'data/paper/readings_2026-12-24.jsonl','utf8').trim().split('\n')){const r=JSON.parse(l);labs[r.t.slice(0,5)]=r;}
for(const n of process.argv.slice(2)){
  const d=R+'research/ui30/rig/tape/'+n+'/';if(!fs.existsSync(d+'head.json')){console.log(n,'no tape yet');continue;}
  const h=JSON.parse(fs.readFileSync(d+'head.json','utf8'));let o={s:null,f:{}},sec=0;const c={n:0,chg:0,gap:0,max:0,noCall:[0,0]},ids={},tr={},keys=new Set();
  for(const [,file] of h.minutes)zlib.gunzipSync(fs.readFileSync(d+file+'.gz')).toString().split('\n').filter(Boolean).forEach((l,i)=>{
    const r=JSON.parse(l);const base=i===0?{s:null,f:{}}:o,f={...base.f};for(const k in r.f||{})f[k]=patch(f[k],r.f[k]);o={t:r.t,s:r.s?patch(base.s,r.s):base.s,f};
    Object.keys(f).forEach(k=>keys.add(k));const s=o.s,q=Math.floor(r.t);if(q===sec||!s?.pos)return;sec=q;const e=ev.get(q);if(!e)return;
    const L=labs[s.now.slice(11,16)]||{},t=L.lab||'',day='2026-12-24',m=/(slight|clear) lean (up|down)/i.exec(t),mu=m?(m[2]==='up'?1:-1)*(m[1].toLowerCase()==='clear'?4:2):0;
    const x={agree:f.agree?.trade?.open?f.agree:null,side:L.watch?{ok:true,day,made:s.published_s-30,calls:L.watch.CE,puts:L.watch.PE}:null,hold:L.premium?{ok:true,day,t:s.now.slice(11,16),events:['CE','PE'].flatMap(k=>L.premium[k]?[{side:k,active:true}]:[])}:null,card:f.trade_card?.held?f.trade_card:null,lab:t?{ok:true,t:s.published_s,path:[{h:120,mu,sd:10}],plain:{rows:[{k:'way',text:t}]}}:null};
    const a={side:s.pos.rr,strike:s.pos.strike,net:e[0],coverage:e[1]},p=OLD.callTotal(s,a,x),w=NEW.callTotal(s,a,x);
    c.n++;if(p.bucket!==w.bucket){c.chg++;const k=p.bucket+'>'+w.bucket;tr[k]=(tr[k]||0)+1;}if(p.bucket==='none')c.noCall[0]++;if(w.bucket==='none')c.noCall[1]++;const g=Math.abs((p.total??0)-(w.total??0));c.gap+=g;c.max=Math.max(c.max,g);
    p.rows.forEach((v,j)=>{const y=w.rows[j];if(v.weight&&v.x!==y.x){const z=ids[v.id]??={differ:0,lost:0};z.differ++;if(y.x===null)z.lost++;}});
  });
  console.log(n,'held seconds',c.n,'badge differs',c.chg,'mean shift',(c.gap/c.n).toFixed(1),'max',c.max.toFixed(1),'no call old/new',c.noCall,JSON.stringify(ids),JSON.stringify(tr));
}
