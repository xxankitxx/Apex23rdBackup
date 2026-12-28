// Proof for docs/196 item 17: the lights row before the first average-price reading of a CALL.
// Takes the installed lightRow() as it is (apex/static/panels.js) and calls it with a view that has a side but no reading yet.
const fs=require('fs');const src=fs.readFileSync('D:/ApexOptions/research/audit213/page/proof/panels_fixed.js','utf8').replace(/\r\n/g,'\n');
const a=src.indexOf('  const STEP = {'),b=src.indexOf('\n  }',src.indexOf('function lightRow()'))+4;
const body=src.slice(a,b);
const run=(view)=>new Function('P','esc','window','SW_MARK','SW_WORD','swSince',body+'\nreturn lightRow();')({swShown:null},s=>String(s),{ApexInsights:{view:()=>view}},{}, {},()=>'' );
const text=h=>h.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
for(const side of ['CE','PE']){const t=text(run({side,strike:25400,state:'waiting',rows:[],avwap:[]}));console.log(side,'=>',t.slice(t.indexOf('Average price rule')));}
