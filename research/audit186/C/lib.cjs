'use strict';
const fs=require('node:fs');
const ROOT='D:/ApexOptions/apex/static/';
const SCR=require('path').join(__dirname,'..','ref').replace(/\\/g,'/')+'/';
const read=f=>fs.readFileSync(f,'utf8');
const section=(src,start,stop)=>{const a=src.indexOf(start),b=src.indexOf(stop,a);if(!(a>=0&&b>a))throw Error('section');return src.slice(a,b);};
function fakeDOM(){
  const map=new Map();
  const get=id=>{ if(!map.has(id))map.set(id,{hidden:false,innerHTML:'',textContent:'',dataset:{}});return map.get(id);};
  return {get,document:{hidden:false,getElementById:get}};
}
function model(file=ROOT+'insight-model.js',depth=1000){
  const w={},factor={quality:1,value:85,detail:'known input',pending:false};
  w.ApexStocks=()=>factor;
  w.ApexLevels=(_s,rr)=>({structure:factor,anchor:{...factor,forStrike:(k,display)=>({...factor,matrix:display?{selected:k+' '+rr,rows:[],swings:{}}:undefined})}});
  w.ApexFlows=(s,rr,{strike,qty})=>({position:factor,sellers:factor,flow:{...factor,ready:true,bidQty:depth,essential:depth>=qty,strike}});
  new Function('window',read(file))(w);return w;
}
function strip(w,appFile=ROOT+'app.js'){
  const dom=fakeDOM();
  new Function('window','document','prEsc',section(read(appFile),'const REF_BOOK =','function refWhy('))(w,dom.document,String);
  return {peer:dom.get('peerBooks'),show:s=>{w.ApexPeers.show(s);const p=dom.get('peerBooks');return {state:p.dataset.state,hidden:p.hidden,html:p.innerHTML,text:p.innerHTML.replace(/<i> \/ <\/i>/g,' / ').replace(/<\/small>/g,': ').replace(/<\/div>/g,' | ').replace(/<[^>]+>/g,'')};}};
}
const OLDAPP=SCR+'old/apex/static/app.js', OLDMODEL=SCR+'model_new.js';
module.exports={read,section,fakeDOM,model,strip,ROOT,SCR,OLDAPP,OLDMODEL};
