import io, sys
root = sys.argv[1]
for rel, old, new in [
    ('tests/challenge171.cjs', "priorBytes=128*1024*1024-bytes;", "priorBytes=192*1024*1024-bytes;"),
    ('apex/static/session-panel.js', "+' / 128 MiB')", "+' / 192 MiB')"),
]:
    p = root + '/' + rel
    s = io.open(p, encoding='utf-8', newline='').read()
    assert s.count(old) == 1, (rel, s.count(old))
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
    print('applied on the copy:', rel)
