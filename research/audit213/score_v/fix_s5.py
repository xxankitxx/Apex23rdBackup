import io, sys
root = sys.argv[1]
for rel, old, new in [
    ('apex/session_evidence.cjs', "  const budget=128*1024*1024;", "  const budget=192*1024*1024;"),
    ('tests/ipc171.cjs', "128*1024*1024-1", "192*1024*1024-1"),
]:
    p = root + '/' + rel
    s = io.open(p, encoding='utf-8', newline='').read()
    assert s.count(old) == 1, (rel, s.count(old))
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
    print('applied on the copy:', rel, '(old text found exactly once)')
