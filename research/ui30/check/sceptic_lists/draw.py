"""The random draw of this check: 30 rows of each list, seed fixed before looking at any row."""
import random
a = sorted(random.Random(20261225194).sample(range(1, 177), 30))
b = sorted(random.Random(20261225250).sample(range(1, 251), 30))
print("doc194_checks", a); print("panels_all", b)
