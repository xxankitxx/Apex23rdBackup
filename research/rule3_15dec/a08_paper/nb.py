import json
res = json.load(open("grid2_results.json"))
for key, lab in (("all36", "money 36 days, crore"), ("first18", "first 18, lakh"), ("last18", "last 18, lakh"), ("live10", "live 10, thousand")):
    div = 1e7 if key == "all36" else (1e5 if key != "live10" else 1e3)
    for mn in (1, 2):
        print(f"\n{lab}  (least {mn} closed family trades)   rule 3 alone: all36 148.84cr, f18 47.4 lakh, l18 310.9 lakh, live 356.6k")
        print("share   " + "".join(f"{m:>9d}m" for m in (45, 60, 75, 90, 105, 120, 150)))
        for sh in (0.5, 0.67, 0.75, 0.9, 1.0):
            print(f"{sh:5.2f}   " + "".join(f"{res[f'fam_sh{sh}_n{mn}_{m}m_r3+'][key]['end_rs'] / div:10.1f}" for m in (45, 60, 75, 90, 105, 120, 150)))
print("\nlosers/trades, least 1")
for sh in (0.5, 0.67, 0.75, 0.9, 1.0):
    print(f"{sh:5.2f}   " + "".join(f"{res[f'fam_sh{sh}_n1_{m}m_r3+']['all36']['lost']:5d}/{res[f'fam_sh{sh}_n1_{m}m_r3+']['all36']['trades']:3d} " for m in (45, 60, 75, 90, 105, 120, 150)))
