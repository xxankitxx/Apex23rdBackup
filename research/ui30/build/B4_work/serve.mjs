import http from 'node:http';import fs from 'node:fs';import path from 'node:path';
const S='D:/ApexOptions/apex/static',W='D:/ApexOptions/research/ui30/build/B4_work',T={'.js':'text/javascript','.css':'text/css','.html':'text/html'};
http.createServer((q,r)=>{const p=q.url.split('?')[0],f=p.startsWith('/static/')?path.join(S,p.slice(8)):path.join(W,p==='/'?'card.html':p);fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':(T[path.extname(f)]||'text/plain')+';charset=utf-8','cache-control':'no-store'});r.end(e?'':b);});}).listen(8844,'127.0.0.1');
setTimeout(()=>process.exit(),+process.argv[2]*60000||600000);
