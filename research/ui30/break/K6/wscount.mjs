// counts what each of my two test servers sends to a listener that does nothing: publications, bytes, and the ticks
const [,,S='20',...P]=process.argv;const t0=Date.now();
const out=await Promise.all(P.map(p=>new Promise(ok=>{const c={port:p,state:0,hb:0,bytes:0,ticks:0};
 const a=new WebSocket(`ws://127.0.0.1:${p}/ws/state`),b=new WebSocket(`ws://127.0.0.1:${p}/ws/ticks`);
 a.onmessage=m=>{if(m.data.length>5000){c.state++;c.bytes+=m.data.length;}else c.hb++;};b.onmessage=()=>c.ticks++;
 a.onerror=b.onerror=()=>{c.error=1;};setTimeout(()=>{a.close();b.close();ok(c);},S*1000);})));
console.log(JSON.stringify(out),((Date.now()-t0)/1000).toFixed(1)+' s');process.exit(0);
