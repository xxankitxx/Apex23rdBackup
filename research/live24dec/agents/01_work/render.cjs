// Prints the words the page paints, from the test suite's own constructed states. No network, no engine.
const fs=require('fs'),path=require('path');
const T=path.join('D:/ApexOptions/tests','live187_panel.cjs');
const js=fs.readFileSync(T,'utf8');
const stop=js.indexOf("test('fold closed");
const body=js.slice(0,stop).replace(/^test\(/gm,'(()=>{})(');
const strip=h=>String(h).replace(/<\/(div|span|b|small|li|em|u|i|strong|p)>/g,' ').replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim();
const f=new Function('require','__dirname','strip',body+`;
 for(const [n,s,x] of [['held',(()=>{const s=heldState();s.heroes=data(102,pos).heroes;return s;})(),sideFiles()],['flat',data(101),sideFiles()],['held, no side files',data(102,{...pos}),null]]){
  const {w,get}=page(memory(),true);w.apexPanelData=x;w.ApexInsights.update(s);
  console.log('\\n#### '+n);
  for(const id of ['posCall','insHeadline','insCall','insReadout'])console.log('['+id+'] '+strip(get(id).innerHTML));
 }`);
f(m=>require(m.startsWith('.')?path.join('D:/ApexOptions/tests',m):m),'D:/ApexOptions/tests',strip);
