'use strict';
// K4-8 in the harness: an opened row with tables, then its reading missing for one publication, then back.
const fs=require('fs'),path=require('path'),ROOT=path.resolve(process.argv[2]),TD=path.join(ROOT,'tests');
const js=fs.readFileSync(path.join(TD,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldOf}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldOf}')(require,TD);console.log=log;
const q=page(memory(),true),f={quality:1,value:85,detail:'known input',pending:false};
const good=(s,rr,{strike})=>({position:f,sellers:f,flow:{...f,ready:true,bidQty:1000,essential:true,strike,detail:'25000CE bid +0.25 over 11s.',facts:{badges:[{tone:'plus',text:'bid up'}],tables:[{title:'Full-quantity exit',head:['Premium','CE','PE'],rows:[['25000CE',1,2],['Other',3,4]]}]}}});
const gone=(s,rr,{strike})=>({position:f,sellers:f,flow:{quality:0,reason:'Building queue history',ready:false,bidQty:1000,essential:true,strike}});
q.w.ApexFlows=good;
const card=q.nodes[2];card.open=true;
const show=tag=>log(tag,'| small:',card.small.textContent,'| parts:',card.lastElementChild.children.map(c=>(c.innerHTML||'').length).join(','),'| lead:',(card.lastElementChild.children[0]?.innerHTML||'').replace(/\s+/g,' ').slice(0,230));
for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));show('good   ');
q.w.ApexFlows=gone;for(const t of [102.5,103])q.w.ApexInsights.update(heldOf(t));show('missing');
q.w.ApexFlows=good;for(const t of [103.5,104])q.w.ApexInsights.update(heldOf(t));show('back   ');
log('paused?',q.get('insHeadline').innerHTML.slice(0,160));
