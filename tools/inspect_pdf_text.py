from glob import glob
from pathlib import Path
ps = sorted(glob('Documentos_Gerados/**/*.pdf', recursive=True), key=lambda x: Path(x).stat().st_mtime, reverse=True)
print('Latest pdf:', ps[0] if ps else None)
if not ps:
    raise SystemExit(0)
fp = ps[0]
print('Reading:', fp)

b = Path(fp).read_bytes()
s = b.decode('latin-1', errors='replace')

for term in ['Carla', 'Carla Cristina', 'Fonteles', 'Secretaria', 'Secreta', 'Secretria', 'Secretria', 'Ivan Gabriel', 'Ivan', 'Rafaelle']:
    print(term, 'found:', term in s)

# show small context around Carla if present
if 'Carla' in s:
    i = s.index('Carla')
    print('\nContext around Carla:')
    print(s[max(0,i-200):i+200])

# show small context around 'Secretaria' or 'Secretria'
for t in ['Secretaria', 'Secretria', 'SECRET']:
    if t in s:
        i = s.index(t)
        print(f"\nContext around {t}:")
        print(s[max(0,i-200):i+200])
