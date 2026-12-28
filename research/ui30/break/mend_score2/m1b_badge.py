"""K4-5, the same fact in the badge under the six cards: "Need 31 more coverage pts" in plain words. py -3.13 m1b_badge.py ROOT
The status line under System and events already says "44 of the 75 points needed" (m1_words.py). No test pinned the old words."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("    return pill(enough?'Coverage ≥ 75 (grade needs more)':`Need ${gap<.01?'<0.01':Number(gap.toFixed(2))} more coverage pts`,enough)+\n",
  "    // K4-5: it read \"Need 31 more coverage pts\" and \"Coverage ≥ 75 (grade needs more)\"\n"
  "    return pill(enough?'75 of 100 points answered, or more':`${gap<.01?'Under 0.01':Number(gap.toFixed(2))} more points needed for a score`,enough)+\n", 1),
])
print('m1b ok')
