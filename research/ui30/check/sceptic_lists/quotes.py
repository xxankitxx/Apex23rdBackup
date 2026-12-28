# every quoted phrase in the check and note cells: is any piece of it (4+ letters words in a row) in the present page files or the engine's words?
import csv, pathlib, re
root = pathlib.Path("D:/ApexOptions/apex")
src = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in (root/"static").iterdir() if p.suffix in (".js", ".html", ".css"))
py = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in list((root/"engine").glob("*.py")) + [root/"gateway.py", root/"book_names.py", root/"preview_server.py", root/"forecast_lab"/"core.py", root/"feed_core.py", root/"launcher.py"] if p.exists())
norm = lambda s: re.sub(r"\s+", " ", s.lower().replace("’", "'"))
S, P = norm(src), norm(py)
def found(q):
    q = norm(q)
    if q in S: return "page"
    if q in P: return "engine"
    # longest run of words without figures
    parts = [x.strip(" .,:;·()") for x in re.split(r"[\d₹%+−–·…:,()\"|/]+| n | rs ", q)]
    parts = [x for x in parts if len(x) >= 5]
    if not parts: return "figures"
    miss = [x for x in parts if x not in S and x not in P]
    return "" if miss else "parts"
for r in csv.DictReader(open("panels_all.csv", encoding="utf-8-sig")):
    out = []
    for c in ("check_on_finished_page", "conflict_or_note"):
        for q in re.findall(r'"([^"]{4,90})"', r[c]):
            if not found(q): out.append(("C" if c[0] == "c" and c[1] == "h" else "N") + ":" + q)
    if out: print(r["no"], "|", " || ".join(out))
