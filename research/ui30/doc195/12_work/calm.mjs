// Which level should the line show? Raw nearest / calm nearest of any kind / calm nearest that has held (else any). Same replay, same charts, three readers.
//   node calm.mjs 23 09:33:48 09:46:27 25400 CE      (for 24 Dec 25500 put the real price of its call is put in)
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
import {Day} from '../11_work/day.mjs'; import {at} from '../11_work/lib.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[,,dd,from,to,K,rr]=process.argv,day='2026-12-'+dd,D=new Day(dd),strike=+K,tin=at(day,from),t1=at(day,to);
const js=fs.readFileSync(path.join(HERE,'after/apex/static/insight-levels.js'),'utf8').replace('  window.ApexLevels = levels;','  levels.shown=shown; window.ApexLevels = levels;'),w={niftyBreadth:[],ApexSwitches:{}};new Function('window',js)(w);
const R=dd==='24'&&K==='25500'?JSON.parse(fs.readFileSync(path.join(HERE,'opp_25500CE.json'),'utf8')):[];let i=0;
const held=(z,way)=>z.reactions.some(x=>x.side===-way);
const V={raw:(d,way,b)=>d.ladder.find(v=>b(v.z)>0)?.z,any:null,tested:null,near:null},state={any:new Map(),tested:new Map(),near:new Map()};
function calm(name,key,d,way,b){
  const st=state[name],id=key+way,q=st.get(id),find=f=>d.ladder.find(v=>f(v.z))?.z,any=()=>find(z=>b(z)>=5*d.w)??find(z=>b(z)>=d.w),first=name==='tested'?find(z=>b(z)>=5*d.w&&held(z,way))??any():name==='near'?find(z=>b(z)>=5*d.w&&b(z)<=25*d.w&&held(z,way))??any():any();
  if(!q?.z||!d.zones.includes(q.z)||b(q.z)<=-2*d.w)st.set(id,{z:first,rival:null,since:d.t});
  else if(!first||first===q.z||name==='near'&&b(q.z)<5*d.w)q.rival=null; else if(name==='any'&&b(first)>=b(q.z))q.rival=null;
  else if(q.rival!==first){q.rival=first;q.since=d.t;} else if(d.t-q.since>=60)st.set(id,{z:first,rival:null,since:d.t});
  return st.get(id).z;
}
const S={};let secs=new Set();
for(const [,t,race,halted,guard,key] of D.PUB){
  if(t<tin-1500||t>t1||guard)continue;const x=D.state(t,race,key);if(!x)continue;const m=x.pack[0]?.anchors?.marks;while(i+1<R.length&&R[i+1][0]<=t-.1)i++;
  if(m){for(const k of D.row.keys()){if(!/\|(CE|PE)$/.test(k)||m[k])continue;const q=D.price(k,t);if(q&&q[2]<=4&&q[1]>=D.open)m[k]=[q[0],Math.min(q[1],x.pack[0].made)];}const r=R[i];if(r&&r[1]>0&&t-r[0]<=5&&t-Math.min(r[2],r[0])<=5)m['25500|CE']=[r[1],Math.min(r[2],r[0],x.pack[0].made)];}
  const s=x.s;if(t>=tin)s.pos={key:'k',strike,rr,expiry:'2026-12-29',t_in:tin,qty:65};w.niftyBreadth=x.pack;w.ApexLevels(s,rr,{brief:true});if(!s.pos)continue;secs.add(Math.floor(t));
  for(const [k,d] of w.ApexLevels.shown)for(const way of [1,-1]){const b=z=>way*(z.p-d.px);for(const name in V){
    const z=name==='raw'?V.raw(d,way,b):calm(name,k,d,way,b),o=S[name]??={n:0,ch:0,held:0,none:0,gap:[],last:{}};o.n++;if(!z)o.none++;else{o.held+=held(z,way);o.gap.push(Math.abs(b(z))/d.px*100);}
    const id=k+way,v=z?z.p:null;if(id in o.last&&o.last[id]!==v)o.ch++;o.last[id]=v;}}
}
const h=secs.size/3600;for(const n in S){const o=S[n];o.gap.sort((a,b)=>a-b);console.log(dd,from,K,rr,n.padEnd(6),'changes an hour, all four places',Math.round(o.ch/h),'· one every',(3600*h/Math.max(1,o.ch)).toFixed(0),'s · has held',(100*o.held/o.n).toFixed(0)+'%','· empty',(100*o.none/o.n).toFixed(1)+'%','· middle distance',o.gap[o.gap.length>>1].toFixed(1)+'%','· nine of ten within',o.gap[Math.floor(o.gap.length*.9)].toFixed(1)+'%');}
