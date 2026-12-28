import fs from 'node:fs'; const A = {}; let n = 0;
for (const f of fs.readdirSync('logs').filter(x => x.endsWith('_seen.json') && (!process.argv[2] || new RegExp(process.argv[2]).test(x)))) { const j = JSON.parse(fs.readFileSync('logs/' + f, 'utf8'));
  for (const [k, by] of Object.entries(j.seen)) for (const [sz, o] of Object.entries(by)) { if (!o || !o.first) continue; n++; const inFirst = new Set(o.first.map(x => x[0] + x[1].slice(0, 40)));
    for (const c of o.cut) (A['CUT ' + c[0] + ' | ' + c[1].slice(0, 60)] ??= []).push(k + '@' + sz + ' ' + c[2] + '/' + c[3] + (c[4] ? ' dots' : ''));
    for (const c of o.over) (A['OVER ' + c[0] + ' "' + c[1] + '" x ' + c[2] + ' "' + c[3] + '"'] ??= []).push(k + '@' + sz + ' ' + c[4] + 'x' + c[5]);
    for (const c of o.small) (A['SMALL ' + c[0] + ' ' + c[1] + ' ' + c[2]] ??= []).push(k + '@' + sz);
    if (o.wide > o.W) (A['WIDE page wider than window'] ??= []).push(k + '@' + sz + ' ' + o.wide + '>' + o.W); } }
console.log('looks', n); for (const [k, v] of Object.entries(A).sort()) console.log(v.length, k, '->', v.slice(0, 3).join(' ; '));
