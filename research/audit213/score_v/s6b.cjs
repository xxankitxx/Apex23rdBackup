'use strict';
// The page's own text filter (insights.js line 12, mend K4-5) applied to the two strings the auditor names.
const fs=require('node:fs'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'../../../apex/static/insights.js'),'utf8').replace(/\r\n/g,'\n').split('\n');
const line=src.find(l=>l.trim().startsWith('const plain='));
const plain=new Function(line+';return plain;')();
for(const s of ['Direction · 25400 CE','25350 CE / 25400 PE · aligned','25350 CE / 25400 PE · 10:20 · prior 101.2 · today 100.4','Direction · 25400 PE'])
  console.log(JSON.stringify(s),'->',JSON.stringify(plain(s)));
