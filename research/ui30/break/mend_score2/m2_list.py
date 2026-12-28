"""K4-3: the Panels list in the header names each entry as the heading that stands on the page. py -3.13 m2_list.py ROOT
insights.js: the fixed names are those of index.html's headings (a test compares them); a section is named by its own heading (h2),
and only one without a heading by its aria-label. The aria-labels themselves are index.html (for_page.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("  const links=[['peerBooks','Conductor books'],['heldcard','Held trade · factor changes'],['marketEvidence','Market evidence'],['liveCard','One total and one word'],['insHow','How to read the total'],['insDetails','Six rows and sentences'],['insBasket','Compare eight premiums'],['insReview','Entry review'],\n"
  "    ['proofDetails','Dashboard status'],['insReadout','Combined reading'],['insLedger','Points by factor'],['insMethod','Score method'],\n"
  "    ['sessionRoom','All-in scenarios'],['sessionZones','Level history'],['sessionBreadth','Cash anchors'],\n"
  "    ['sessionQueue','Order events'],['sessionRisk','Writer pressure'],['sessionHealth','Availability'],\n"
  "    ['swatch','Side Watch'],['insWatch','Anchor & level detail'],...ids.map((id,i)=>[id,factors[i]])];\n"
  "  const visited=new Set(links.map(x=>x[0]));\n"
  "  for(const node of document.querySelectorAll('main > section, main section[aria-label]')) {\n"
  "    if(!node.id) node.id='jump-'+node.classList[0];\n"
  "    if(!visited.has(node.id) && visited.add(node.id)) links.push([node.id,node.getAttribute('aria-label')||node.id]);\n"
  "  }\n",
  "  // K4-3: every entry is named as the heading that stands on the page at its place (a test compares these with index.html).\n"
  "  // It read \"Dashboard status\" for System and events, \"Score method\" for How the six-row score works, and so on.\n"
  "  const links=[['peerBooks','Conductor books'],['heldcard','The six market readings, at entry and now'],['marketEvidence','The six rows (one of the nine readings)'],['liveCard','Live trade and total score'],['insHow','How to read this'],['insDetails','Details · the six rows'],['insBasket','Compare eight premiums'],['insReview','Entry review'],\n"
  "    ['proofDetails','System and events'],['insReadout','Details · the points and every sentence'],['insLedger','Where the points came from'],['insMethod','How the six-row score works'],\n"
  "    ['sessionRoom','All-in comparison & runner targets'],['sessionZones','Support & resistance · 30 minutes'],['sessionBreadth','Fifty stocks & cash volume anchors'],\n"
  "    ['sessionQueue','Order events & price impact'],['sessionRisk','Writer pressure · expiries & stress scenarios'],['sessionHealth','Availability & system health'],\n"
  "    ['swatch','Side watch'],['insWatch','Anchor confirmations & nearby levels'],...ids.map((id,i)=>[id,factors[i]])];\n"
  "  const visited=new Set(links.map(x=>x[0])), late=new Set();\n"
  "  // A section is named by its own heading, without the small print in it; only one without a heading by its aria-label.\n"
  "  const headed=node=>{ try { const h=node.querySelector('h2'); return h?[...h.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join(' ').replace(/\\s+/g,' ').trim():''; } catch { return ''; } };\n"
  "  const named=node=>headed(node)||node.getAttribute('aria-label')||node.id;\n"
  "  for(const node of document.querySelectorAll('main > section, main section[aria-label]')) {\n"
  "    if(!node.id) node.id='jump-'+node.classList[0];\n"
  "    if(!visited.has(node.id) && visited.add(node.id)) { late.add(node.id); links.push([node.id,named(node)]); }\n"
  "  }\n", 1),
 ("      const target=el(o.value);\n"
  "      o.disabled=!target;                       // docs/194: a hidden panel is named with its reason; the jump lands on its home\n",
  "      const target=el(o.value);\n"
  "      if(target && late.has(o.value)) titles.set(o.value,named(target));     // a name the page wrote after this list was built (\"Trigger\")\n"
  "      o.disabled=!target;                       // docs/194: a hidden panel is named with its reason; the jump lands on its home\n", 1),
])
print('m2 ok')
