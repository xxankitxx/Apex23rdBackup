import io, sys
p = sys.argv[1]
s = io.open(p, encoding='utf-8', newline='').read()
old = "    LEVEL_HISTORY_REPAIR: true,      // Doc 198: retain completed tests through ordinary late prints"
new = "    LEVEL_HISTORY_REPAIR: false,     // recommended true: an ordinary late print no longer erases the tested levels"
assert s.count(old) == 1, s.count(old)
io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
print('S3 fix applied on the copy; old text found exactly once')
