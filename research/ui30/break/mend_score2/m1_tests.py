"""K4-5, the expectations that pinned the old words of the status line (the coordinator's decision). py -3.13 m1_tests.py ROOT
dashboard_169.cjs: /Peers complete/ four times -> /other books compared/ (the two that must NOT match keep their meaning: the line then
says "other books not compared"). acceptance171.cjs: /stale mark/i -> /held price is old/i. Nothing else is touched."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
T = sys.argv[1].rstrip('/') + '/tests/'
sub(T + 'dashboard_169.cjs', [
 ("assert.match(status.textContent,/Peers complete/);", "assert.match(status.textContent,/other books compared/);", 2),
 ("assert.doesNotMatch(status.textContent,/Peers complete/);", "assert.doesNotMatch(status.textContent,/other books compared/);assert.match(status.textContent,/other books not compared/);", 2),
])
sub(T + 'acceptance171.cjs', [
 ("assert.match(get('proofStatus').textContent,/stale mark/i);", "assert.match(get('proofStatus').textContent,/six rows: no score, the held price is old/);", 1),
])
print('m1 tests ok')
