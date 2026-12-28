const fs=require('fs'),T='D:/ApexOptions/tests/';
let js=fs.readFileSync(T+'live187_panel.cjs','utf8');
js=js.replaceAll("source('insights.js')","fs.readFileSync('"+__dirname.replace(/\\/g,'/')+"/insights.patched.js','utf8')");
const own=`
{ let pass=0;
  const real=performance.now.bind(performance);let shift=0;performance.now=()=>real()+shift;
  const {w,get}=page(memory(),false);const s=heldState();s.heroes=data(102,pos).heroes;w.apexPanelData=sideFiles();
  w.ApexInsights.update(s);const live=get('posCall').innerHTML;assert.match(live,/HOLD|STAY AWAY/);pass++;
  const num=/<b class[^>]*>([^<]+)<\\/b>/.exec(live)[1];
  shift+=12000;w.ApexInsights.update({...s,published_s:114,blackout:{on:true}});
  let h=get('posCall').innerHTML;console.log(h);assert.match(h,/PAUSED/);assert.match(h,/1[12]s old/);assert.ok(h.includes('>'+num+'<'));assert.equal(get('posCall').hidden,false);pass++;
  shift+=20000;w.ApexInsights.update({...s,published_s:134,blackout:{on:true}});assert.match(get('posCall').innerHTML,/3[12]s old/);pass++;
  shift+=40000;w.ApexInsights.update({...s,published_s:174,blackout:{on:true}});assert.equal(get('posCall').innerHTML,'');assert.equal(get('posCall').hidden,true);pass++;
  w.ApexInsights.update({...s,published_s:175});assert.match(get('posCall').innerHTML,/HOLD|STAY AWAY/);pass++;
  w.ApexInsights.update({...s,published_s:176,pos:null,blackout:{on:true}});assert.equal(get('posCall').innerHTML,'');pass++;   // sold: gone at once
  const q=page(memory(),false),few=heldState();few.heroes=data(102,pos).heroes;delete few.voice;few.forecast=null;q.w.apexPanelData={};
  q.w.ApexInsights.update(few);h=q.get('posCall').innerHTML;console.log(h);assert.match(h,/ONLY \\d OF \\d READINGS · no call/);assert.match(h,/>[+−]?\\d+</);pass++;
  console.log('OWN',pass);performance.now=real;}
`;
const at=js.indexOf("// ------------------------------------------------------------ 6. the page");
if(at<0)throw Error('marker');
new Function('require','__dirname','process',js.slice(0,at)+own+js.slice(at))(require,T.slice(0,-1),process);
