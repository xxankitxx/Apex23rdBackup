import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); import bench
for d,m in bench.run(bench.pair).items():
    f=bench.load()['data'][d]['facts']; print(d,'E' if f['expiry'] else 'V' if f['eve'] else '-',' '.join(f"{x.i//60}:{'A' if x.book=='apex_edge' else 'O'}{x.rr[0]}{x.r:+.0f}" for x in m))
