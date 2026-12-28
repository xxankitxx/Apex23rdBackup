"""K2-4: a delay that stands at the limit of 5 s switched the score on and off. py -3.13 m1_lag.py ROOT (tree, or D:/ApexOptions)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("  function pauseReason(s,stale) {\n",
  "  // The limit of the delay stays 5 s either way (insight-model.js validLag). A delay that stands at the limit switched\n"
  "  // the score on and off with every publication: once outside, it counts again only when it is back within LAG_BACK.\n"
  "  const LAG_BACK=4.5; let lagOut=0;\n"
  "  function lagSide(s) {\n"
  "    const x=s.health?.lag_s, was=lagOut;\n"
  "    return lagOut=!Number.isFinite(x)?0:x>5||was>0&&x>LAG_BACK?1:s.mode==='live'&&(x< -5||was<0&&x< -LAG_BACK)?-1:0;\n"
  "  }\n"
  "  function pauseReason(s,stale) {\n", 1),
 ("    if(s.health?.lag_s>5)return 'Scores paused · market lag over 5s';", "    if(s.health?.lag_s>5||lagOut>0)return 'Scores paused · market lag over 5s';", 1),
 ("      if (document.body.classList.contains('stale') || s.blackout?.on || s.health?.lag_s>5 || s.conductor?.inputs?.paused ||",
  "      const lag=lagSide(s);\n      if (document.body.classList.contains('stale') || s.blackout?.on || s.health?.lag_s>5 || lag>0 || s.conductor?.inputs?.paused ||", 1),
 ("      if(!model.validLag(s)){\n", "      if(!model.validLag(s) || lag<0){\n", 1),
])
print('m1 ok')
