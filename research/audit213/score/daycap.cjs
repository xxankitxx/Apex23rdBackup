'use strict';
// Audit 213 (score): the saved day file of 23 Dec, row by row, with the bytes the installed observer adds to each row.
// Added bytes are those measured by rowsize.cjs (fixture) and setup_size.cjs (the AVWAP setup object, 355 to 431 bytes).
const fs=require('node:fs'),readline=require('node:readline');
const file=process.argv[2], budget=128*1024*1024;
const cases={stub127:127,setup355:355,setup431:431};
const sum={},hit={};
for(const k in cases){sum[k]=0;hit[k]=null;}
let rows=0,flat2=0,held=0,real=0,lastAt=null,firstAt=null;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
readline.createInterface({input:fs.createReadStream(file)}).on('line',line=>{
  if(!line)return;
  rows++;
  const len=Buffer.byteLength(line)+1; real+=len;
  const other=line.includes('"other":{'), m=/^\{"at":([0-9.]+)/.exec(line), at=m?Number(m[1]):null;
  if(other)flat2++; if(!line.includes('"trade":null'))held++;
  if(at!==null){lastAt=at; firstAt??=at;}
  for(const k in cases){
    const S=cases[k];
    // quoteClock 103 + gradeVersion 17 + 45 other; proof 664 with a 127-byte stub; otherProof 669 with the stub
    sum[k]+=len+165+(664-127+S)+(other?669-127+S:0);
    if(hit[k]===null && sum[k]>budget)hit[k]={row:rows,at:at&&ist(at)};
  }
}).on('close',()=>{
  console.log(file,'rows',rows,'· with a second option',flat2,'· held',held,'· bytes',real,'· first',ist(firstAt),'last',ist(lastAt));
  for(const k in cases)console.log(k,'day file would be',sum[k],'bytes =',(sum[k]/1048576).toFixed(1),'MiB of 128 ·',
    hit[k]?'LIMIT REACHED at row '+hit[k].row+' of '+rows+', '+hit[k].at+' IST: '+(rows-hit[k].row)+' later rows not written':'limit not reached');
});
