'use strict';
// usage: node probe1.cjs ROOT   (what the harness shows for the title line, the readout and the status line)
const A=require('assert'),fs=require('fs'),path=require('path'),ROOT=path.resolve(process.argv[2]),TD=path.join(ROOT,'tests');
const js=fs.readFileSync(path.join(TD,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldOf}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldOf}')(require,TD);console.log=log;
const q=page(memory(),true);
for(const t of [100.75,101.5,102,102.5,103])q.w.ApexInsights.update(heldOf(t));
log('HEAD',q.get('insHeadline').innerHTML);
log('READ',q.get('insReadout').innerHTML.replace(/\s+/g,' ').slice(0,900));
log('CARDS',q.nodes.map(n=>n.small.textContent).join(' | '));
const all=[q.get('insReadout').innerHTML,...q.nodes.flatMap(n=>[n.small.textContent,n.lastElementChild.innerHTML,...n.lastElementChild.children.map(c=>c.innerHTML)])].join('\n');
log('CEPE',[...all.matchAll(/.{0,25}(?:^|[^A-Za-z])(?:CE|PE)(?![A-Za-z]).{0,20}/g)].slice(0,8).map(m=>m[0]));
const f=page(memory(),true);for(const t of [100.75,101.5,102])f.w.ApexInsights.update(data(t));
log('FLAT HEAD',f.get('insHeadline').innerHTML);
