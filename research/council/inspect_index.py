import re

with open('apex/static/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

print('Length of index.html:', len(text))
for m in re.finditer(r'id=["\']([^"\']+)["\']', text):
    id_name = m.group(1)
    if any(k in id_name.lower() for k in ['pos', 'trade', 'band', 'rail', 'cmt', 'comm', 'voice', 'decis', 'hud', 'card', 'box']):
        print('ID:', id_name)
