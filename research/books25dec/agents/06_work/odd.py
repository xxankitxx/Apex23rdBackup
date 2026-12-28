import pandas as pd; pd.set_option('display.width',220,'display.max_columns',30,'display.max_colwidth',90)
d=pd.read_pickle('r3.pkl'); T={'t28_core','t28_d46','t28_core_fill','t28_d46_fill','t28_all','premium_momentum','adv_expand','straddle_spike'}
x=d[(d.day>='2026-11-09')&(d.d0<.51)&d.books.map(lambda b:not set(b)&T)]
print(x[['day','time','K','rr','spot','a0','dl','d0','d1','exp','reason','r0','r1','books']].assign(books=x.books.str[:5]).to_string())
