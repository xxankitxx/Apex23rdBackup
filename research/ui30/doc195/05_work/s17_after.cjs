'use strict';
// The colours of the card on all recorded held seconds of the eight trades, today and with the patch, from the card's own code.
const fs=require('fs'),src=fs.readFileSync(__dirname+'/s13_green.cjs','utf8').split("const cnt=")[0];
const ALL=new Function('require','__dirname','console',src.replace("'use strict';",'')+';return A;')(require,__dirname,{log(){}});
const T0=1766554614.2,g={};new Function('window',fs.readFileSync(__dirname+'/patched/tests/live_card_25dec_states.js','utf8'))(g);const RIG=g.RIG;
for(const [nm,dir] of [['today','orig'],['with the patch','patched'],['after 04','patched04']]){
  const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(__dirname+'/'+(fs.existsSync(__dirname+'/'+dir+'/apex/static/'+f)?dir:'patched')+'/apex/static/'+f,'utf8'))(w);
  const L=w.ApexLiveCard,k=L.control({store:{getItem:()=>null,setItem(){}},clock:()=>0,wall:()=>T0});let bar=0,barW=0,num=0,numW=0,missB=0,missN=0;
  for(const x of ALL){const v={...RIG.view(RIG.FOR),sale:{net:x.said,units:x.qty,of:x.qty,ageMs:900},cost:{rs:300,points:.5,even:x.even}},t=RIG.trade({units:x.qty,paid:x.paid,now:x.px,netRs:x.now,stop:x.paid*.88,target:x.paid*1.2,best:Math.max(x.px,x.paid)}),m=k.step(v,t).m;
    const r=m.rail,p=r.marks.find(q=>q.k==='PAID'),b=(r.tone??(p&&r.now>=p.at?'for':'against'))==='for',n=m.money.tone==='for',win=x.said>0;
    if(b){bar++;if(!win)barW++;}else if(win)missB++;if(n){num++;if(!win)numW++;}else if(win)missN++;}
  console.log(nm.padEnd(15),'seconds',ALL.length,'| bar green',bar,'of them a sale loses',barW,'| profit green',num,'of them a sale loses',numW,'| a sale gains but not green: bar',missB,'profit',missN);
}
