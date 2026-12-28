"""K2-7: a kept picture of the score without its small lines is not taken back. py -3.13 m5_shelf.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("      if(typeof m?.key==='string' && Number.isFinite(m.at) && m.call && m.share && Array.isArray(m.rows)) memory.set(m.key,{...m,rows:new Map(m.rows)});\n",
  "      if(typeof m?.key==='string' && Number.isFinite(m.at) && m.call && m.share && m.lines && typeof m.lines==='object' && Array.isArray(m.rows)) memory.set(m.key,{...m,rows:new Map(m.rows)});\n", 1),
])
print('m5 ok')
