import hashlib
from pathlib import Path

doc = Path('docs/106_FIVE_HUNDRED_AGENTS_HONEST_RECONCILIATION_AND_CAUSAL_SYSTEM_24NOV.md').read_text(encoding='utf-8')
lines = [l for l in doc.splitlines() if l.startswith('| `') and 'SHA-256' not in l]
print(f'Found {len(lines)} table rows:')
all_ok = True
for l in lines:
    parts = [p.strip().strip('`') for p in l.split('|')[1:3]]
    file_path, exp_hash = parts[0], parts[1]
    act_hash = hashlib.sha256(Path(file_path).read_bytes()).hexdigest()
    match = (act_hash == exp_hash)
    if not match:
        all_ok = False
    print(f"  {file_path}: {'MATCH' if match else 'MISMATCH'}")
print('All match:', all_ok)
