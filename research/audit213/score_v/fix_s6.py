import io, sys
root = sys.argv[1]
for rel, old, new in [
    ('apex/static/insights.js', "'Direction · '+a.strike+' '+a.side", "'Direction · '+a.strike+' '+(a.side==='CE'?'CALL':'PUT')"),
    ('apex/static/insight-model.js', "const pair=s.ce+' CE / '+s.pe+' PE';", "const pair=s.ce+' CALL / '+s.pe+' PUT';"),
]:
    p = root + '/' + rel
    s = io.open(p, encoding='utf-8', newline='').read()
    assert s.count(old) == 1, (rel, s.count(old))
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
    print('applied on the copy:', rel)
