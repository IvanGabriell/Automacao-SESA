import fitz
from pathlib import Path
p = Path('Documentos_Gerados') / 'Diarias_SESA_12345678901234567890.pdf'
if not p.exists():
    print('Generated PDF not found:', p)
    raise SystemExit(1)

doc = fitz.open(str(p))
print('Pages:', len(doc))
for i, page in enumerate(doc):
    print('\n--- Page', i+1, '---')
    rect = page.rect
    print('Page size (points):', rect.width, rect.height)
    images = page.get_images(full=True)
    print('Images found:', len(images))
    for img_index, img in enumerate(images):
        xref = img[0]
        pix = fitz.Pixmap(doc, xref)
        print(f' Image {img_index}: xref={xref}, size={pix.width}x{pix.height} px')

    blocks = page.get_text('dict')['blocks']
    text_spans = []
    for b in blocks:
        if b['type'] == 0:
            for line in b['lines']:
                for span in line['spans']:
                    text_spans.append((span['text'].strip(), span['size'], span['font'], span['bbox']))
    # Show bottom page spans
    bottom_y = rect.height - 240
    print('\nBottom text spans:')
    for t in text_spans:
        if t[3][1] >= bottom_y:
            print(t)
print('\nDone')
