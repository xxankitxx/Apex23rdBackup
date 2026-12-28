"""K4-6: the button "Show scores" under System and events never appeared. py -3.13 m3_button.py ROOT
Cause: with the live card in the page `original` and `collapsed` are false by design (the card is checked whatever the folds do),
and the button's rule was built from those two. Now it also shows when the six rows are put away with "Use original view"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'dashboard-health.js', [
 ("    const link=$('recoverScores');\n"
  "    link.hidden=!(c&&hidden&&window.ApexInsights);\n",
  "    // K4-6: with the live card in the page `hidden` is never true, so this button never came. It comes while the six rows\n"
  "    // are put away (\"Use original view\" in the Panels list), and brings them back.\n"
  "    const link=$('recoverScores');\n"
  "    link.hidden=!(c&&(hidden||c.original)&&window.ApexInsights);\n", 1),
])
print('m3 ok')
