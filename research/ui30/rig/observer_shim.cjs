'use strict';
// Loaded before the REAL observer (apex/session_evidence.cjs, unchanged). Two things only:
// 1. its clock is the session clock of the scenario, 2. it answers "ok" when a publication has been handled, so the
// server can fill its histories at full speed before the page opens. Lines "clock<TAB>t<TAB>speed" set the clock.
const real=Date.now.bind(Date),RealDate=Date;let base=real(),from=real(),speed=1;
const now=()=>base+(real()-from)*speed;
global.Date=class extends RealDate{constructor(...a){a.length?super(...a):super(now());}static now(){return Math.floor(now());}};
const rl=require('node:readline'),create=rl.createInterface;
rl.createInterface=function(...args){
  const io=create.apply(this,args),on=io.on.bind(io);
  io.on=(name,fn)=>name!=='line'?on(name,fn):on('line',line=>{
    if(line.startsWith('clock\t')){const [,t,v]=line.split('\t');base=Number(t)*1000;from=real();speed=Number(v);return;}
    try{fn(line);}finally{if(!line.startsWith('anchors\t'))process.stdout.write('ok\n');}
  });
  return io;
};
