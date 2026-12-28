import {Day} from '../11_work/day.mjs';import {load,at} from '../11_work/lib.mjs';
const c=process.cpuUsage.bind(process);let t=Date.now(),u=c();
const mark=n=>{const x=c(u);console.log(n,'wall',((Date.now()-t)/1000).toFixed(1),'cpu',((x.user+x.system)/1e6).toFixed(1));t=Date.now();u=c();};
const D=new Day('24');mark('construct');
let n=0;D.play(()=>load('D:/ApexOptions/apex/static/insight-levels.js',{sw:{LEVEL_HISTORY_REPAIR:true}}),()=>{n++;},{side:'PE',to:at('2026-12-24','09:18:00')});mark('3 minutes, '+n);
D.futureOnly=true;n=0;D.play(()=>load('D:/ApexOptions/apex/static/insight-levels.js',{sw:{LEVEL_HISTORY_REPAIR:true}}),()=>{n++;},{side:'PE',to:at('2026-12-24','09:18:00')});mark('3 minutes future only, '+n);
