import os

for root, _, files in os.walk('apex'):
    for f in files:
        if f.endswith('.py'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                for idx, line in enumerate(fp):
                    if '"pos"' in line and ':' in line and '{' not in line:
                        print(f"{p}:{idx+1}: {line.strip()[:100]}")
