'use strict';
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const control=path.resolve(process.argv[2]),root=path.resolve(__dirname,'..');
assert.notEqual(root,control);
function load(folder,candidate){
  const w={};
  const code=fs.readFileSync(path.join(folder,'apex/static/insight-levels.js'),'utf8');
  const marker="window.ApexLevels = levels;";
  assert.equal(code.split(marker).length,2);
  new Function('window',code.replace(marker,marker+'window.stamp=stamp;'+
    (candidate?'window.first=firstBalance;':'')))(w);
  return w;
}
const a=load(control,false),b=load(root,true);
let times=0,linear=0,binary=0,count=0;
function compare(v){assert.equal(b.stamp(v),a.stamp(v),String(v));times++;}
for(let i=-120;i<=86400;i++)compare(i+.375);
for(const x of [NaN,Infinity,-Infinity,-0,0,null,undefined,-.3,1e20,1e99,-1e88,'4',{},[]])compare(x);
const samples=[];
for(let i=0;i<=900;i++){
  const v=i*2+Math.floor(i/4);
  samples.push({get 0(){count++;return v},1:i});
}
let queries=0;
for(const size of [0,1,2,9,30,31,181,301,901]){
  const rows=samples.slice(0,size);
  for(let t=-1;t<=size*3;t+=.5){
    count=0;
    const expected=rows.find(p=>p[0]>=t);
    linear+=count;count=0;
    assert.equal(b.first(rows,t),expected);
    binary+=count;
    assert.ok(count<=Math.ceil(Math.log2(size+1)));
    queries++;
  }
}
assert.ok(binary<linear);
console.log(JSON.stringify({times,queries,linear,binary}));
