'use strict';
const fs=require('node:fs'),vm=require('node:vm');
const w={};vm.runInNewContext(fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8'),{window:w});
const {assess}=w.ApexEvidence;
const names=['anchor','stocks','flow','position','structure','sellers'],B=[15,20,30,12,15,8];
const raw=(v,q,conf)=>{const o=Object.fromEntries(names.map((id,i)=>[id,{value:v[i],quality:q[i]}]));if(conf!==undefined)o.anchor.confirmation=conf;return o;};
const show=(label,a)=>console.log(label.padEnd(58),'cov',a.coverage,'score',a.score,'grade',a.grade,'robust',a.robust,'lo',a.lo);
// 185: "At 75 unanimous points the missing 25 exactly equals one-third of 75"
show('75 unanimous (stocks+queue+12+... q so that cov=75)',assess(raw(Array(6).fill(100),[1,1,1,1,0,1-5/8]),true,false));   // 15+20+30+12+0+3 = 80? adjust below
// exact coverage 75: drop OI(12)+sellers(8) = 80 ; need 75 -> S/R quality 2/3: 15+20+30+10 = 75
show('cov exactly 75, all +100',assess(raw(Array(6).fill(100),[1,1,1,0,2/3,0]),true,false));
show('cov 75 + 1e-9, all +100',assess(raw(Array(6).fill(100),[1,1,1,0,2/3+1e-10,0]),true,false));
show('cov 74.999999, all +100',assess(raw(Array(6).fill(100),[1,1,1,0,2/3-1e-7,0]),true,false));
show('cov 75 by float (0.1+0.2 style)',assess(raw(Array(6).fill(100),[1,1,1,0,.1+.2+.1+.2+.0666666666666667,0]),true,false));
show('cov 100, all +100, pending',assess(raw(Array(6).fill(100),Array(6).fill(1)),true,true));
show('cov 100, all +100, confirmation -1 (counter)',assess(raw(Array(6).fill(100),Array(6).fill(1),-1),true,false));
show('cov 100, all +100, not essential',assess(raw(Array(6).fill(100),Array(6).fill(1)),false,false));
show('cov 85, AVWAP missing, others +100, pending=false',assess(raw([null,100,100,100,100,100],[0,1,1,1,1,1]),true,false));
show('cov 100, lo exactly 35: values 67.5',assess(raw(Array(6).fill(67.5),Array(6).fill(1)),true,false));
show('cov 100, values 67.49',assess(raw(Array(6).fill(67.49),Array(6).fill(1)),true,false));
show('cov 100, queue quality 0',assess(raw(Array(6).fill(100),[1,1,0,1,1,1]),true,false));
// exhaustive grid: invariants
let n=0,bad=0,dir=0,minDir=200,num=0;
const qs=[0,2/3,1],vs=[-100,35,100];
function rec(i,v,q){
  if(i===6){
    for(const ess of [true,false])for(const pend of [true,false])for(const conf of [undefined,-1]){
      const a=assess(raw(v,q,conf),ess,pend);n++;
      const cov=q.reduce((s,x,j)=>s+x*B[j],0);
      if(a.score!==null){num++;if(!(cov>=75-1e-9&&ess&&q[2]>0))bad++;}
      if(a.score===null&&cov>=75&&ess&&q[2]>0){bad++;}
      if(/supported/.test(a.grade)){dir++;minDir=Math.min(minDir,cov);
        if(a.score===null||pend||!(cov>75)||Math.abs(a.score)<35||(conf!==undefined&&conf*a.net<0&&q[0]>0))bad++;}
    }
    return;
  }
  for(const qq of (i===0||i===3||i===5?[0,1]:qs))for(const vv of (qq?vs:[0])){v[i]=vv;q[i]=qq;rec(i+1,v,q);}
}
rec(0,[],[]);
console.log('grid',n,'numeric',num,'directional',dir,'lowest coverage with a directional grade',minDir,'invariant violations',bad);
