from glob import glob
from pathlib import Path
from PyPDF2 import PdfReader

ps = sorted(glob('Documentos_Gerados/**/*.pdf', recursive=True), key=lambda x: Path(x).stat().st_mtime, reverse=True)
if not ps:
    print('Nenhum PDF encontrado')
    raise SystemExit(0)
fp = ps[0]
print('Lendo:', fp)
reader = PdfReader(fp)
text = ''
for p in reader.pages:
    try:
        text += p.extract_text() or ''
    except Exception as e:
        print('erro extrair page', e)

print('--- Conteúdo extraído (primeiros 1000 chars) ---')
print(text[:1000])

for term in ['Carla', 'Carla Cristina', 'Fonteles', 'Secretaria', 'Secretária', 'Executiva', 'Ivan Gabriel']:
    print(term, 'found:', term in text)

# show context around Carla
if 'Carla' in text:
    i = text.index('Carla')
    print('\nContext around Carla:')
    print(text[max(0,i-200):i+200])
else:
    print('\nCarla not found in extracted text')