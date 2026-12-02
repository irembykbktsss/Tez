"""Verify the delivered package without running a research experiment."""
from pathlib import Path
import hashlib
import json
import sys

PACKAGE = Path(__file__).resolve().parent


def verify():
    manifest = json.loads((PACKAGE / 'SHA256SUMS.json').read_text(encoding='utf-8'))
    problems = []
    for name, expected in manifest.items():
        path = (PACKAGE / name).resolve()
        if not path.is_relative_to(PACKAGE):
            problems.append('Gecersiz dosya yolu: ' + name)
        elif not path.is_file():
            problems.append('Eksik dosya: ' + name)
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            problems.append('Dosya ozeti uyusmuyor: ' + name)
    if problems:
        raise ValueError('\n'.join(problems))
    if not manifest:
        raise ValueError('Dosya listesi bos.')
    return len(manifest)


if __name__ == '__main__':
    try:
        count = verify()
    except (OSError, ValueError) as exc:
        print('HATA: ' + str(exc), file=sys.stderr)
        sys.exit(1)
    print(f'Paket butunlugu: OK ({count} dosya)')
