import fs from 'node:fs';import zlib from 'node:zlib';
const o=JSON.parse(zlib.gunzipSync(fs.readFileSync(process.argv[2]||'lv24_on.json.gz')));
const ist=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const q=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s.length?+s[Math.min(s.length-1,Math.floor(p*s.length))].toFixed(1):null;};
console.log(o.day,'kept',o.secs.length,ist(o.secs[0][0]),ist(o.secs.at(-1)[0]));
const W=Object.values(o.zones).map(z=>z.w);console.log('width middle',q(W,.5),'range',q(W,.05),q(W,.95));
const names={};for(const z of Object.values(o.zones))for(const s of z.s){const k=s.replace(/[\d.]+/g,'').trim();names[k]=(names[k]||0)+1;}console.log(names);
// state of a level at time t on the side of the price
const HOR=2700;
const st=(z,tt,side)=>{const t=(tt+19800)%86400;const r=z.r.filter(x=>x[0]<=t&&t-x[0]<HOR),f=z.f.filter(x=>x[0]<=t&&t-x[0]<HOR);return {held:r.filter(x=>x[1]===side).length,bro:f.filter(x=>x[1]===side&&x[2]!=='timeout').length,stall:f.filter(x=>x[1]===side&&x[2]==='timeout').length,all:r.length+f.length};};
const res={up:[],dn:[],tup:[],tdn:[],n:0};let last={up:null,dn:null},ch={up:0,dn:0};
const dur=[];for(let i=0;i<o.secs.length;i++){const [t,px,ids]=o.secs[i],dt=Math.min(5,(o.secs[i+1]?.[0]??t+1)-t);
  const L=ids.map(id=>({id,...o.zones[id]})).map(z=>({...z,d:z.p-px,a:Math.abs(z.p-px)})).sort((a,b)=>a.a-b.a);
  const up=L.find(z=>z.d>0),dn=L.find(z=>z.d<0);
  for(const [k,z,side] of [['up',up,-1],['dn',dn,1]]){if(z){res[k].push(z.a);if(z.id!==last[k]){ch[k]++;last[k]=z.id;}}}
  const tu=L.find(z=>z.d>0&&st(z,t,-1).held),td=L.find(z=>z.d<0&&st(z,t,1).held);if(tu)res.tup.push(tu.a);if(td)res.tdn.push(td.a);res.n++;}
const h=(o.secs.at(-1)[0]-o.secs[0][0])/3600;
for(const k of ['up','dn'])console.log(k,'nearest away p10/50/90/99',q(res[k],.1),q(res[k],.5),q(res[k],.9),q(res[k],.99),'changes an hour',(ch[k]/h).toFixed(0));
for(const k of ['tup','tdn'])console.log(k,'nearest TESTED away p10/50/90/99',q(res[k],.1),q(res[k],.5),q(res[k],.9),q(res[k],.99),'share of rows',(res[k].length/res.n).toFixed(3));
for(const hms of process.argv.slice(3)){const i=o.secs.findLastIndex(x=>ist(x[0])<=hms),[t,px,ids]=o.secs[i];console.log('\n'+hms,'price',px);
  for(const z of ids.map(id=>({id,...o.zones[id]})).sort((a,b)=>b.p-a.p)){const s=st(z,t,Math.sign(px-z.p)||1),sB=st(z,t,-(Math.sign(px-z.p)||1));console.log('  ',z.p.toFixed(2).padStart(9),(z.p-px).toFixed(1).padStart(7),'w',z.w,'held',s.held,'broke',s.bro,'stalled',s.stall,'| other side held',sB.held,'broke',sB.bro,'stalled',sB.stall,'| born',new Date(z.c*1000).toISOString().slice(11,19),z.s.join(' + ').slice(0,80));}}
