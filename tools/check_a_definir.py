import fitz
p='Documentos_Gerados/Diarias_SESA_X.pdf'
d=fitz.open(p)
page=d[0]
text=page.get_text('blocks')
found=False
for b in text:
    if 'A DEFINIR' in str(b[4]):
        print('Found block with A DEFINIR:', b)
        found=True
if not found:
    print('A DEFINIR not found as text blocks')
