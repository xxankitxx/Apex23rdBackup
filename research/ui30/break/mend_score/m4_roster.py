"""Row 62: the comparison of books says why it cannot be shown (the page prints it in app.js). py -3.13 m4_roster.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insight-model.js', [
 ("    const none={state:'unavailable'};\n",
  "    // docs/194 row 62: the reason goes with it, for the strip (app.js). Not enumerable, so saved records and their comparisons are unchanged.\n"
  "    const none=why=>Object.defineProperty({state:'unavailable'},'why',{value:why});\n", 1),
 ("       !Array.isArray(a.rows) || !valid(s.published_s)) return none;\n",
  "       !Array.isArray(a.rows) || !valid(s.published_s)) return none(!a?'no list of books sent':a.stale?'the list of books is old':\n"
  "         a.key!==p.key||a.t_in!==p.t_in||a.rr!==p.rr||a.src!==p.src?'the list is for another trade':'this trade cannot be checked');\n", 1),
 ("    if((size && c.members!=null && !members) || (!declared && !members)) return none;\n", "    if((size && c.members!=null && !members) || (!declared && !members)) return none('the book list does not match');\n", 1),
 ("    if(!expected.size || expected.size!==names.length || expected.has(p.src) || names.some(b=>!known(b))) return none;\n",
  "    if(!expected.size || expected.size!==names.length || expected.has(p.src) || names.some(b=>!known(b))) return none('the book list does not match');\n", 1),
 ("    if(declared && (allowed.size!==a.expected.length || a.expected.some(b=>!expected.has(b)))) return none;\n",
  "    if(declared && (allowed.size!==a.expected.length || a.expected.some(b=>!expected.has(b)))) return none('the book list does not match');\n", 1),
])
print('m4 ok')
