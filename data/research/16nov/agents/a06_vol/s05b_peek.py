"""s05b: what an account trade record carries (to map it back to the book's own trade and photograph)."""
from common import lab
res = lab.account()
d = "2026-11-16"
print({k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in res[d].items()})
t = res[d]["trades"][0]
print({k: (v if not isinstance(v, (dict, list)) else f"{type(v).__name__}[{len(v)}]") for k, v in t.items()})
print(res[d]["counts"])
B = lab.books_by_day()
bt = B[d]["c20_9y"]["trades"][0]
print({k: (v if not isinstance(v, (dict, list)) else f"{type(v).__name__}[{len(v)}]") for k, v in bt.items()})
