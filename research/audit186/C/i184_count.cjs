const fs=require('fs');let t=fs.readFileSync('D:/ApexOptions/tests/ideas184_model.cjs','utf8');
const a="assert.ok(compared>2500,String(compared));"; if(!t.includes(a))throw Error('anchor');
t=t.replace(a,"console.log('COMPARED',compared,'distinct outcomes',seen.size,[...seen].sort().join(' | '));");
new Function('require','__dirname','module','exports',t)(require,'D:/ApexOptions/tests',module,exports);
