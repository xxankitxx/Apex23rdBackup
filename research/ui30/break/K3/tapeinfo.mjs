import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape',clock=t=>new Date((t+19800)*1000).toISOString().slice(11,23);
for(const name of ['apex','orb','loss','ce']){
  const dir=path.join(T,name),head=JSON.parse(fs.readFileSync(path.join(dir,'head.json'),'utf8'));let s=null,n=0,prev=null,first=null,last=null,size=0,ch=[];
  for(const [,m] of head.minutes)for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){
    const r=JSON.parse(l);if(r.s)s=patch(s,r.s);n++;first??=r.t;last=r.t;
    const k=s.pos?s.pos.key+'@'+s.pos.t_in:s.pos_pending?'pending '+JSON.stringify(s.pos_pending):'flat';if(k!==prev){ch.push(clock(r.t)+' '+k+' trades '+(s.trades||[]).length+' lag '+s.health?.lag_s+' bo '+JSON.stringify(s.blackout));prev=k;}
    if(n===50)size=JSON.stringify(s).length;
  }
  console.log(name,clock(first),clock(last),n,'publications, one is',size,'bytes');for(const c of ch)console.log('   ',c);
  console.log('   head keys',Object.keys(head),'trades',head.trades?.length);
}
