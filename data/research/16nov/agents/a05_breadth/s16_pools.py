"""s16: the sibling vote as an arbitration question: which pool keeps c20_9y's own entry vetoes alive?
(c20_9s, c20_9v and c20_9x fire on the entries c20_9y's IV-rich / OI-wall vetoes refuse, and the account takes them.)"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import lab

base = lab.account()
for members in (["c20_9y"], ["c20_9y", "c20_9t"], ["c20_9y", "c20_9v", "c20_9x", "c20_9t"], ["c20_9y", "c20_9s"], ["c20_9y", "c20_9x"],
                ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]):
    print("\n----- pool", members)
    r = lab.account(members=members)
    lab.summary(r, show=True)
    lab.compare(r, base)

# the same thing as an admission rule on the present pool: a sibling may trade only when c20_9y is busy in a position of
# its own (never when c20_9y is flat and silent, i.e. when c20_9y's own vetoes refused the entry)
B = lab.books_by_day()


def admit(trig, m, t, taken, books):
    if m["book"] == "c20_9y":
        return None
    for y in books.get("c20_9y", {}).get("trades") or []:
        ty = y.get("trigger_t") if y.get("trigger_t") is not None else y["t_in"]
        if ty <= trig < y["t_out"]:          # c20_9y triggered earlier and is still in that trade: known at the trigger
            return None
    return "c20_9y is flat and did not fire"


print("\n----- present pool, a sibling admitted only while c20_9y itself is in a trade (its own vetoes respected when it is flat)")
r = lab.account(admit=admit)
s = lab.summary(r, show=True)
print("  refused:", s["blocked"])
lab.compare(r, base)
