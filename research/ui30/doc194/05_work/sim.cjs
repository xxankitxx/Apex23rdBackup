'use strict';
// Word-steadying rules on 24 Dec: the call total recomputed with the PRESENT insight-model.js (agent 04's inputs).
const fs=require('fs');global.window={evidenceObserver:true};
require('D:/ApexOptions/apex/static/insight-model.js');const E=window.ApexEvidence;
const H=t=>new Date((t+19800)*1000).toISOString().slice(11,19),day='2026-12-24';
const inputs=(m,at,s,x)=>{ if(!m)return; s.voice.now=m.now;
  if(m.watch)x.side={ok:true,day,made:at,calls:m.watch.CE,puts:m.watch.PE};
  if(m.premium)x.hold={ok:true,day,events:['CE','PE'].flatMap(q=>Array(m.premium[q]).fill({active:true,side:q}))};
  if(m.lab)x.lab={plain:{rows:[{k:'way',text:m.lab}]}}; };
const series=[]; // {name,flat,pts:[{t,total,n,b,key}]}  null = pause
const T=new Map();
for(const l of fs.readFileSync(__dirname+'/../../agents/04_work/in24.jsonl','utf8').trim().split('\n')){
  const r=JSON.parse(l),k=r.trade.join();if(!T.has(k))T.set(k,{name:H(r.trade[1])+' '+r.contract[0]+r.contract[1],pts:[]});
  const side=r.contract[1],strike=r.contract[0],m=r.m,x={agree:r.a+r.d?{agree:Array(r.a).fill(1),disagree:Array(r.d).fill(1)}:null};
  const s={mode:'live',now:day+' '+H(r.at),published_s:r.at,pos:{key:r.trade[0],t_in:r.trade[1],src:r.trade[3]},voice:{},forecast:{rows:[]}};
  inputs(m,r.at,s,x);
  if(m&&m.held?.key===r.trade[0]){s.voice.hold={cond:{readings:(m.held.conditions||[]).map(c=>({dir:c[1]}))}};}
  const f=m?.forecast?.[side];if(f)s.forecast.rows=[{side,tag:'exe',strike:f.strike,up:f.up,down:f.down}];
  const c=r.halted?null:E.callTotal(s,{side,strike,net:r.reading[0],coverage:r.reading[1]},x);
  T.get(k).pts.push({t:r.at,key:k,c});
}
for(const v of T.values())series.push(v);
for(const w of ['main','other']){
  const v={name:'flat '+w,flat:true,pts:[]};
  for(const l of fs.readFileSync(__dirname+'/flat24.jsonl','utf8').trim().split('\n')){
    const r=JSON.parse(l);if(r.w!==w)continue;const side=r.c[1],strike=r.c[0],x={};
    const s={mode:'live',now:day+' '+H(r.at),published_s:r.at,pos:null,voice:{},forecast:{rows:[]}};inputs(r.m,r.at,s,x);
    if(r.m?.forecast)s.forecast.rows=['CE','PE'].filter(q=>r.m.forecast[q]).map(q=>({side:q,tag:'exe',strike:r.m.forecast[q].strike,up:r.m.forecast[q].up,down:r.m.forecast[q].down}));
    v.pts.push({t:r.at,key:r.c[0]+r.c[1],c:r.h||strike==null?null:E.callTotal(s,{side,strike,net:r.r[0],coverage:r.r[1]},x)});
  }
  series.push(v);
}
const zone=(x)=>x>=20?1:x<=-20?-1:0;
// rule(prev,t,total)-> state {z,since}: z shown word; since: when the raw word first disagreed
function word(st,t,x,M,S){
  const raw=zone(x); if(!st||raw===st.z)return {z:raw,w:null};
  const w=st.w??t, line=raw>st.z?(st.z===-1?-20:20):(st.z===1?20:-20);
  const far=Math.abs(x-line)>=M;
  // with S: a crossing by M counts at once, a smaller one after S seconds. S=Infinity: margin only; M=Infinity: time only.
  return far||t-w>=S-1e-9?{z:raw,w:null}:{z:st.z,w};
}
function run(v,M,S){
  let st=null,key=null,last=null,o={rows:0,ch:0,off:0,longest:0,maxgap:0,late:[],short5:0,times:[]},since=0,rawz=null,rawAt=0;
  for(const p of v.pts){
    if(!p.c||p.c.total==null||p.c.n<3||p.t-(last??p.t)>4.5||p.key!==key){ if(!p.c||p.c.total==null||p.c.n<3){st=null;last=null;key=null;continue;} st=null;since=p.t;rawz=null; }
    const was=st;st=word(st,p.t,p.c.total,M,S);const raw=zone(p.c.total);
    if(raw!==rawz){rawz=raw;rawAt=p.t;}
    o.rows++;
    if(was&&was.z!==st.z){o.ch++;if(p.t-since<5)o.short5++;since=p.t;o.late.push(p.t-rawAt);o.times.push(p.t);}
    if(st.z!==raw){o.off++;o.longest=Math.max(o.longest,p.t-rawAt);const l=raw>st.z?(st.z===-1?-20:20):(st.z===1?20:-20);o.maxgap=Math.max(o.maxgap,Math.abs(p.c.total-l));}
    last=p.t;key=p.key;
  }
  return o;
}
module.exports={series,run,zone,H,E};
if(require.main===module){
  for(const v of series){const t=v.pts.filter(p=>p.c?.total!=null&&p.c.n>=3);const tot=t.map(p=>p.c.total);
    const edge=tot.filter(x=>x>=19.5&&x<20||x<=-19.5&&x>-20).length,near=tot.filter(x=>Math.abs(Math.abs(x)-20)<=5).length;
    console.log(v.name,'rows',v.pts.length,'paused',v.pts.filter(p=>!p.c).length,'under3',v.pts.filter(p=>p.c&&p.c.n<3).length,'rounding edge',edge,'within 5 of a line',near);}
  const R=[['now',0,0],['3 pts only',3,1/0],['5 pts only',5,1/0],['8 pts only',8,1/0],['3 s only',1/0,3],['5 s only',1/0,5],['10 s only',1/0,10],['5 pts or 5 s',5,5],['5 pts or 10 s',5,10],['5 pts or 15 s',5,15],['8 pts or 10 s',8,10],['10 pts or 10 s',10,10],['10 pts or 15 s',10,15],['10 pts or 20 s',10,20]];
  for(const [n,M,S] of R){
    const a=series.map(v=>run(v,M,S)),h=a.slice(0,-2),sum=(k,b=h)=>b.reduce((x,o)=>x+o[k],0),L=h.flatMap(o=>o.late).sort((x,y)=>x-y);
    console.log(n.padEnd(16),'held changes',h.map(o=>o.ch).join('/'),'=',sum('ch'),'| gone <5s',sum('short5'),'| word≠number line',(100*sum('off')/sum('rows')).toFixed(1)+'%','longest',Math.max(...h.map(o=>o.longest)).toFixed(0)+'s','furthest',Math.max(...h.map(o=>o.maxgap)).toFixed(1),'| late med/max',(L[L.length>>1]||0).toFixed(1),(L.at(-1)||0).toFixed(1),'| flat',a.slice(-2).map(o=>o.ch+'('+o.short5+')').join(' '));
  }
}
