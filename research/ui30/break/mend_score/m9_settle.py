"""K2-12: after a start or a pause the first total of EACH option waits for its three answers (at most five seconds),
not only the option that is read first. After research/ui30/break/K2/fix3.py. py -3.13 m9_settle.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("    if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back", "    if(m.ready!==coldAt && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back", 1),
 ("c=null; } else { settled=true; if(c) m.back=null; }", "c=null; } else { m.ready=coldAt; if(c) m.back=null; }", 1),
 ("let coldAt=null, settled=false;", "let coldAt=null;", 1),
 ("{ coldAt=s.published_s; settled=false; }", "coldAt=s.published_s;", 1),
])
print('m9 ok')
