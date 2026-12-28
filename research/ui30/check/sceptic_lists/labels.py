# every fixed label the ORIGINAL scripts draw (th, small, summary, h3, h4, legend, caption, button), by file and line, with the class names of the lines around
import pathlib, re, csv
root = pathlib.Path("D:/ApexOptions/research/ui30/build/static_before")
sel = " ".join(r["selector"] + " " + r["name"] + " " + r["check_on_finished_page"] + " " + r["conflict_or_note"] for r in csv.DictReader(open("panels_all.csv", encoding="utf-8-sig")))
used = set(re.findall(r"[\w-]{3,}", sel))
for p in sorted(root.glob("*.js")):
    t = p.read_text(encoding="utf-8")
    cls = {}
    for n, line in enumerate(t.splitlines(), 1):
        for m in re.finditer(r'class(?:Name)?\s*=\s*\\?["\'`]([^"\'`]+)', line):
            for c in re.findall(r"[A-Za-z][\w-]{2,}", re.sub(r"\$\{[^}]*\}", " ", m.group(1))):
                cls.setdefault(c, n)
    miss = [(c, n) for c, n in cls.items() if c not in used]
    print("==", p.name, len(cls), "classes,", len(miss), "not named in the panel list")
    print("  ", ", ".join(f"{c}:{n}" for c, n in miss)[:3800])
