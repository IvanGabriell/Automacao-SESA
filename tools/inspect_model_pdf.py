import fitz
import sys
from pathlib import Path

pdf_path = Path('modelo_padrao.pdf')
if not pdf_path.exists():
    print('PDF not found:', pdf_path)
    sys.exit(1)

doc = fitz.open(str(pdf_path))
print('Pages:', len(doc))
for i, page in enumerate(doc):
    print('\n--- Page', i+1, '---')
    rect = page.rect
    print('Page size (points):', rect.width, rect.height)
    print('Page size (cm):', rect.width/72*2.54, rect.height/72*2.54)

    # Images
    images = page.get_images(full=True)
    print('Images found:', len(images))
    for img_index, img in enumerate(images):
        xref = img[0]
        pix = fitz.Pixmap(doc, xref)
        print(f' Image {img_index}: xref={xref}, size={pix.width}x{pix.height} px')
    
    # Text blocks
    blocks = page.get_text('dict')['blocks']
    text_blocks = []
    for b in blocks:
        if b['type'] == 0:
            for line in b['lines']:
                for span in line['spans']:
                    text_blocks.append((span['text'], span['size'], span['font'], span['bbox']))
    # Sort by y position
    text_blocks_sorted = sorted(text_blocks, key=lambda t: t[3][1])
    print('Text spans (text, size, font, bbox) sample:')
    for t in text_blocks_sorted[:60]:
        print(t)

    # Also show bottom area blocks
    bottom_y = rect.height - 200
    print('\nText spans near bottom of page (y >=', bottom_y, '):')
    for t in text_blocks_sorted:
        if t[3][1] >= bottom_y:
            print(t)

print('\nDone')
