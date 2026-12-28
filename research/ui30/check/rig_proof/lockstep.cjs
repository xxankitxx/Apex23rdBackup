'use strict';
// Loaded before a rig's server.mjs (node --require). The server itself is not changed: only its clock (performance.now) and its
// timers stand still until the parent sends {to: milliseconds}. So no publication is lost however busy the laptop is, and two
// versions of the server can be compared publication by publication. The answer says how many websocket messages were written,
// so the parent knows how many to wait for.
let now=0,id=1,frames=0;const due=[],net=require('node:net'),write=net.Socket.prototype.write;
performance.now=()=>now;
global.setTimeout=(fn,ms=0,...a)=>{const t={at:now+Math.max(0,ms||0),id:id++,fn,a};due.push(t);return t;};
global.clearTimeout=t=>{const i=due.indexOf(t);if(i>=0)due.splice(i,1);};
net.Socket.prototype.write=function(d,...a){if(Buffer.isBuffer(d)&&d[0]===0x81)frames++;return write.call(this,d,...a);};
process.on('message',async m=>{
  for(;;){
    due.sort((x,y)=>x.at-y.at||x.id-y.id);
    if(!due.length||due[0].at>m.to)break;
    const t=due.shift();now=Math.max(now,t.at);t.fn(...t.a);
    await new Promise(r=>setImmediate(r));
  }
  now=Math.max(now,m.to);process.send({at:now,frames});
});
