// One line of a large file at a time, never the whole file in memory.
import fs from 'node:fs';
export function* lines(file){
  const fd=fs.openSync(file,'r'),buf=Buffer.allocUnsafe(1<<20);let rest=[],size=0,n;
  try{while((n=fs.readSync(fd,buf,0,buf.length,null))>0){
    let a=0,i;
    while((i=buf.indexOf(10,a))>=0&&i<n){
      const part=Buffer.from(buf.subarray(a,i));yield size?Buffer.concat([...rest,part]).toString('utf8'):part.toString('utf8');rest=[];size=0;a=i+1;
    }
    if(a<n){rest.push(Buffer.from(buf.subarray(a,n)));size+=n-a;}
  }}finally{fs.closeSync(fd);}
}
