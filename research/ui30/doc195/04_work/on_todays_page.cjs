'use strict';
// Runs giveback_195.cjs against the page as it is today (no patch). Reads only, writes nothing.   node on_todays_page.cjs
const fs=require('node:fs'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'patched/tests/giveback_195.cjs'),'utf8');
new Function('require','__dirname','process','console',src)(require,'D:/ApexOptions/tests',process,console);
