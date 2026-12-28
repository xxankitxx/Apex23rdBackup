"""K4-8: an opened row of the six lost its tables while its reading was missing for a moment. py -3.13 m4_tables.py ROOT
Cause: explain() builds the row anew from the newest reading; a reading that is missing brings none or fewer tables, so the
row fell by hundreds or thousands of pixels (AVWAP 2,898 to 185) and the text below jumped away. Now the tables that the
last reading had and this one has not stay at the end of the row, under a line with their time, for the same option and
the same trade only (paintedFor.key). The heading still says "Unavailable"; a row with a reading shows only its own."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("  function explain(target,r,heading) {\n",
  "  // K4-8: an opened row lost its tables whenever its reading was missing for a moment, and the text below jumped away.\n"
  "  // The tables that the last reading had and this one has not stay at the end of the row, under a line that gives their\n"
  "  // time, for the same option and the same trade only. The heading above says that the row has no reading now; a row\n"
  "  // that has a reading never shows anything but its own.\n"
  "  const keptTables=new WeakMap();\n"
  "  const tablesIn=html=>html.split(/(?=<table)/).filter(t=>t.startsWith('<table')).map(t=>t.slice(0,t.indexOf('</table>')+8));\n"
  "  const tableName=t=>/<caption>([^<]*)/.exec(t)?.[1]||'';\n"
  "  function explain(target,r,heading) {\n", 1),
 ("    set(lead,heading+said.map(x=>`<p>${esc(x)}</p>`).join(''));\n"
  "    set(facts,factsHtml(r.facts,said));\n"
  "    set(points,contributions(r));\n"
  "    set(charts,matrix(r.matrix));\n"
  "    set(items,r.items.length?`<ul>${r.items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'');\n"
  "  }\n",
  "    const now=[factsHtml(r.facts,said),contributions(r),matrix(r.matrix),r.items.length?`<ul>${r.items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''];\n"
  "    const key=paintedFor?.key, kept=keptTables.get(target);\n"
  "    let old='';\n"
  "    if(r.quality) keptTables.set(target,{key,clock:frame?.current?.clock,html:now.join('')});\n"
  "    else if(key && kept?.key===key) {\n"
  "      const have=new Set(tablesIn(now.join('')).map(tableName)), lost=tablesIn(kept.html).filter(t=>!have.has(tableName(t)));\n"
  "      if(lost.length) old=`<div class=\"ins-meta\"><i class=\"ins-aged\">${kept.clock?'Snapshot of '+esc(kept.clock)+' IST':'Earlier snapshot'} · no usable reading since</i></div>`+lost.join('');\n"
  "    }\n"
  "    set(lead,heading+said.map(x=>`<p>${esc(x)}</p>`).join(''));\n"
  "    set(facts,now[0]);\n"
  "    set(points,now[1]);\n"
  "    set(charts,now[2]);\n"
  "    set(items,now[3]+old);\n"
  "  }\n", 1),
])
print('m4 ok')
