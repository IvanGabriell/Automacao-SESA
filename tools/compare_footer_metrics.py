import fitz
from pathlib import Path

def extract_footer_info(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    blocks = page.get_text('dict')['blocks']
    found = {}
    for b in blocks:
        if b['type']==0:
            for line in b['lines']:
                for span in line['spans']:
                    t = span['text'].strip()
                    if 'Secretaria da Saúde' in t:
                        found['secretaria'] = (t, span['size'], span['font'], span['bbox'])
                    if 'Av. Almirante Barroso' in t:
                        found['endereco'] = (t, span['size'], span['font'], span['bbox'])
                    if 'GOVERNO DO ESTADO DO CEARÁ' in t:
                        found['governo'] = (t, span['size'], span['font'], span['bbox'])
    return found

model = Path('modelo_padrao.pdf')
gen = Path('Documentos_Gerados/Diarias_SESA_12345678901234567890.pdf')

print('Comparando rodapé:')
info_model = extract_footer_info(model)
info_gen = extract_footer_info(gen)

for key in ('secretaria','endereco','governo'):
    print('\n--', key)
    print('modelo:', info_model.get(key))
    print('gerado:', info_gen.get(key))
