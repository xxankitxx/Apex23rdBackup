// What the picture costs the page: prepare + scene for 16 levels with up to 30 tests each, as level-live.js does it once a second. node time_scene.cjs
const L=require('./level-scene.js');
const levels=[];for(let i=0;i<16;i++)levels.push({id:i,at:25300+i*12.5,w:2.5,tests:Array.from({length:30},(_,k)=>[36000-k*170-i*7,k%2?1:-1,k%3?'held':'break'])});
let kept,c=process.cpuUsage(),n=20000,x=0;const t=performance.now();
for(let i=0;i<n;i++){const r=L.prepare({price:25400+Math.sin(i/50)*20,age:1,now:36000+i,usual:6.45,minutesLeft:200,levels,trade:{side:'PE',units:780,net:4000,now:155,delta:-.58,gamma:.0014,stop:135.5,target:null,targetPoints:-50}},kept);kept=r.kept;x+=L.scene(r.data).length+L.scene(r.data,{small:true}).length;}
const u=process.cpuUsage(c);console.log(n+' pictures, both sizes: '+((u.user+u.system)/1000/n).toFixed(3)+' ms of processor time each ('+((performance.now()-t)/n).toFixed(3)+' ms by the clock, laptop busy), '+Math.round(x/n/2)+' letters');
