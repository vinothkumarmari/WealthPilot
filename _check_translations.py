"""Find missing SMS translations and tooltip gaps."""
import re, glob
from app.translations import TRANSLATIONS

missing = set()
all_keys = set()
for f in glob.glob('app/templates/*.html'):
    content = open(f, 'r', encoding='utf-8', errors='ignore').read()
    keys = re.findall(r"""\{\{\s*t\('([^']+)'\)\s*\}\}""", content)
    for k in keys:
        all_keys.add(k)
        if k not in TRANSLATIONS:
            missing.add(k)

print(f'Total t() keys in templates: {len(all_keys)}')
print(f'Missing from TRANSLATIONS: {len(missing)}')
for m in sorted(missing):
    print(f'  - {m}')
