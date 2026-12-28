// Verifier page_v, P3: call the installed lightRow() of apex/static/panels.js with a side and no average-price reading yet.
// My own cut of the function: from "const STEP =" to the line before "function drawLights".
const fs=require('fs');
const file=process.argv[2]||'D:/ApexOptions/apex/static/panels.js';
const src=fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n');
const a=src.indexOf("  const STEP = {"), b=src.indexOf("  function drawLights()");
if(a<0||b<0) throw new Error('cut points not found');
const body=src.slice(a,b);
const run=(view)=>new Function('P','esc','window','SW_MARK','SW_WORD','swSince','$',body+'\nreturn lightRow();')(
  {swShown:null}, s=>String(s), {ApexInsights:{view:()=>view}}, {}, {}, ()=>'', ()=>null);
const text=h=>h.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
const cases=[
  ['CE, no reading yet (avwap empty)', {side:'CE',strike:25400,state:'waiting',rows:[],avwap:[]}],
  ['PE, no reading yet (avwap empty)', {side:'PE',strike:25400,state:'waiting',rows:[],avwap:[]}],
  ['CE, avwap missing',                {side:'CE',strike:25400,state:'waiting',rows:[]}],
  ['no view at all',                   null],
  ['CE, first reading arrived',        {side:'CE',strike:25400,state:'live',rows:[],avwap:[{label:'15m put below',state:'pass'},{label:'Futures',state:'wait'},{label:'5m bounce',state:'wait'},{label:'1m hold',state:'wait'}]}],
];
for(const [name,v] of cases){const t=text(run(v));console.log(name.padEnd(34),'=>',t.slice(t.indexOf('Average price rule')));}
