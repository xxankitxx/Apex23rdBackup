// Verifier page_v, P5: the session panel's own lines for a held trade (session-panel.js 305-308), run with the file's own helpers.
const fs=require('fs');
for(const file of ['D:/ApexOptions/apex/static/session-panel.js','D:/ApexOptions/research/audit213/page_v/fixed/session-panel.js']){
  const src=fs.readFileSync(file,'utf8').split(/\r?\n/);
  const a=src.findIndex(l=>l.includes("const own=rows.find(")), stmt=src.slice(a,a+4).join('\n');
  const found=src.slice(0,20).filter(l=>/^  const (esc|fmt|rs|note)=/.test(l)).join("\n"); const helpers="const ok=Number.isFinite, plain=x=>x==null?\"\":String(x);\n"+found;
  const f=new Function('rows',helpers+'\nlet out="";\n'+stmt+'\nreturn out;');
  const text=h=>h.replace(/<[^>]+>/g,'').replace(/&#39;/g,"'");
  console.log(file.includes('page_v')?'my fixed copy :':'installed     :');
  console.log('  estimate case ->',text(f([{basisKind:'source',netRs:-1576,sourceRs:5850,basis:'best bid'}])));
  console.log('  account case  ->',text(f([{basisKind:'account',netRs:-1576,sourceRs:5850,basis:'order book'}])));
}
const app=fs.readFileSync('D:/ApexOptions/apex/static/app.js','utf8');
console.log('app.js, shown strings with "signal price":',(app.match(/signal price/g)||[]).length,'; the events list rewrites the engine words:',/replace\(\/rule price\/gi, "signal price"\)/.test(app));
