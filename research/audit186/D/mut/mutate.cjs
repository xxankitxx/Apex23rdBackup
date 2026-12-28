'use strict';
const fs=require('node:fs'),path=require('node:path'),{spawnSync}=require('node:child_process');
const src=fs.readFileSync('D:/ApexOptions/apex/static/insight-levels.js','utf8');
let test=fs.readFileSync('D:/ApexOptions/tests/ideas184_levels.cjs','utf8');
test=test.replace("path.join(root,'apex/static/insight-levels.js')","process.env.MUT")
  .replace("path.join(__dirname,'test_ideas184_avwap_producer.py')","'D:/ApexOptions/tests/test_ideas184_avwap_producer.py'")
  .replace("const root=path.join(__dirname,'..');","const root='D:/ApexOptions';");
fs.writeFileSync(path.join(__dirname,'t.cjs'),test);
const M=[
 ['none (control)','',''],
 ['5m grid','(at-OPEN)%300===0 &&',''],
 ['5m not in the future','lag>=0 && lag<=300','lag<=300'],
 ['5m age <= 5 min','lag>=0 && lag<=300','lag>=0'],
 ['5m span covers bounce','b.span>=5+lag/60 && b.span<=60 &&',''],
 ['5m looks','count(c.looks,5) &&',''],
 ['follow needs lag>=60','lag>=60 && typeof c.follow','typeof c.follow'],
 ['1m looks','&& count(c.one,1)) ? c : null',') ? c : null'],
 ['5m at>=09:20','at>=OPEN+300 && ',''],
 ['run>=15','o.run>=15 && ',''],
 ['run<=span<=60','o.run<=o.span && o.span<=60 &&',''],
 ['since matches run','endT-since===o.run*60 && ',''],
 ['since>=open','since>=OPEN && ',''],
 ['o.chart true',' && o.chart===true;',';'],
 ['15m grid','(clock(c[0])-OPEN)%900===0 &&',''],
 ['15m starts inside run','clock(c[0])-900>=since && ',''],
 ['15m not in the future','clock(c[0])<=endT && ',''],
 ['15m looks','count(c[1],15) && count(c[2],1) &&',''],
 ['15m looks consistency','c[1]>=15*c[2] && c[1]<=14*60+c[2]','true'],
 ['15m closed before 5m began','closed.find(c=>clock(c[0])<=from)','closed[0]'],
 ['bounce still held','g.follow===true && g.held)','g.follow===true)'],
 ['prices still in setup','valid(out.line) && buy.px>out.line && valid(sell.prior) && sell.px<sell.prior','true'],
 ['ref today/prior',"['today','prior'].includes(c.ref) && ",''],
 ['held boolean',"typeof c.held==='boolean' && ",''],
];
for(const [name,a,b] of M){
  if(a&&!src.includes(a)){console.log('NOT FOUND',name);continue;}
  const file=path.join(__dirname,'m.js');fs.writeFileSync(file,a?src.replace(a,b):src);
  const r=spawnSync('node',[path.join(__dirname,'t.cjs')],{env:{...process.env,MUT:file,APEX_PORT:'8964',PYTHONDONTWRITEBYTECODE:'1'},encoding:'utf8',input:''});
  const fails=(r.stderr.match(/^FAIL .*/gm)||[]).map(s=>s.slice(0,90));
  console.log((r.status===0?'SURVIVES':'killed  ').padEnd(9),name.padEnd(30),fails.length?fails.join(' || '):'');
}
