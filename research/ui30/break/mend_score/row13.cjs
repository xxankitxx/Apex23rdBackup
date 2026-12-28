// Row 13: what does the queue row say for a strike that the frame of ten seconds ago did not hold?   node row13.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),T=path.join('D:/ApexOptions','tests');
const js=fs.readFileSync(path.join(T,'ideas182_queue.cjs'),'utf8'),stop='// ---- Full-quantity exit';
const Q=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {flow,make,hold,warm,carry,hero,read,T,day}')(require,T);
const show=(label,f)=>console.log(label,JSON.stringify({ready:f.ready,quality:f.quality,value:f.value,reason:f.reason||'',face:f.face||'',detail:String(f.detail||'').slice(0,90)}));
Q.warm(12,25000);                                                    // twelve seconds of frames round 25000
let s=Q.make(12,25000);show('same strike, history there      ',Q.flow(s,'CE',{strike:25000,qty:1040}).flow);
s=Q.make(13,25100);Q.flow.prepare?.(s);show('ATM moved two steps, new strike 25200',Q.flow(s,'CE',{strike:25200,qty:1040}).flow);
s=Q.make(14,25100);show('one second later                     ',Q.flow(s,'CE',{strike:25200,qty:1040}).flow);
Q.warm(3,25000);s=Q.make(3,25000);show('page three seconds old (cold)        ',Q.flow(s,'CE',{strike:25000,qty:1040}).flow);
