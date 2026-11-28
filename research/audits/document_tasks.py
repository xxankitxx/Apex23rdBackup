"""Read every documentation file and index dated task/status evidence without executing it."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/research/document_tasks_17nov'
PATTERN = re.compile(r'\[ \]|\bTODO\b|still open|not (?:yet )?(?:built|implemented|fixed)|pending work|to repair|still running|next steps|remaining work|^##.*(?:open|pending|packages)', re.I)


def main():
    records = []
    for path in sorted((ROOT / 'docs').rglob('*')):
        if not path.is_file() or path.suffix.lower() not in ('.md', '.txt', '.html'):
            continue
        raw = path.read_bytes()
        lines = raw.decode('utf-8-sig', errors='replace').splitlines()
        hits = [{'line': i + 1, 'text': line, 'context': '\n'.join(lines[max(0, i-1):i+3])}
                for i, line in enumerate(lines) if PATTERN.search(line)]
        records.append({'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(raw).hexdigest(),
                        'lines': len(lines), 'task_markers': hits})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'inventory.json').write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'{len(records)} documents, {sum(len(r["task_markers"]) for r in records)} status/task markers indexed')


if __name__ == '__main__':
    main()
