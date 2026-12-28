"""Case names in each changed node test: in the closest pre-Saturday copy and now. Lists cases removed or renamed, and added."""
import pathlib, re
R = pathlib.Path("D:/ApexOptions"); W = R / "research/audit213/tests"
pat = re.compile(r"""(?:^|[;\s{(])(?:test|ok|check|it|t|T|c)\(\s*(['"`])((?:\\.|(?!\1).)*)\1\s*,""", re.M)
tot_old = tot_new = 0
for line in open(W / "closest_index.txt", encoding="utf-8"):
    m = re.match(r"(tests/\S+): closest (\S+) ", line)
    if not m or m.group(1).endswith(".py"): continue
    rel, old = m.groups()
    a = [x[1] for x in pat.findall((R / old).read_text("utf-8", "replace"))]; b = [x[1] for x in pat.findall((R / rel).read_text("utf-8", "replace"))]
    tot_old += len(a); tot_new += len(b)
    gone = [x for x in a if x not in b]; new = [x for x in b if x not in a]
    print(f"{rel}: {len(a)} -> {len(b)} named cases; removed/renamed {len(gone)}, added {len(new)}")
    for x in gone: print("    - " + x[:170])
    for x in new: print("    + " + x[:170])
print("total named cases", tot_old, "->", tot_new)
