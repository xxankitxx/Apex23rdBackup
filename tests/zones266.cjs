'use strict';
// Check the whole mutable desk as well as the market-facing answer. Only
// generated price streams. The test-local observer exposes internal maps.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const base=path.resolve(process.argv[2]),root=path.resolve(__dirname,'..');
assert.notEqual(base,root);
function load(folder,repair){
  const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:repair}};
  const src=fs.readFileSync(path.join(folder,'apex/static/insight-levels.js'),'utf8');
  let loops=0;
  const text=src.replace('window.ApexLevels = levels;', 'window.ApexLevels = levels;window.state=cross;')
    .replace('for (const [name,until] of z.src) {', 'for (const [name,until] of z.src) {count();');
  new Function('window','count',text)(w,()=>++loops);
  return {w,L:w.ApexLevels,count:()=>loops};
}
let total=0,states=0,old=0,now=0;
for(const repair of [false,true]){
  const a=load(base,repair),b=load(root,repair);
  for(let i=0;i<3370;i++){
    const t=50000+i,s={now:'2027-01-01 10:00:00',w0:'2027-01-05',mode:'live',published_s:t,reconnects:+(i>1200)};
    if(i===1850){a.L.interrupt();b.L.interrupt();}
    a.w.observerInputs={state:s}; b.w.observerInputs={state:s};
    for(let k=0;k<(i===3250?139:5);k++){
      const px=(k+1)*100+(i%33===0?0:Math.round(Math.sin(.065*i+k)*100)/20);
      const stamp=i%77===0?t-2:t;
      assert.deepStrictEqual(b.L.cross(s,k,stamp,px),a.L.cross(s,k,stamp,px));total++;
    }
    if(!(i%41)||i===3369){assert.deepStrictEqual(b.w.state,a.w.state);states++;}
  }
  old+=a.count();now+=b.count();
}
assert.ok(old>now && now>0);
console.log(JSON.stringify({total,states,sourceIterations:[old,now]}));
