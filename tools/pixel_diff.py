import fitz
from PIL import Image, ImageChops
from pathlib import Path

MODEL = Path('modelo_padrao.pdf')
GEN = Path('Documentos_Gerados/Diarias_SESA_12345678901234567890.pdf')
OUT = Path('tools/pixel_diff_out')
OUT.mkdir(exist_ok=True)

if not MODEL.exists():
    print('Modelo não encontrado:', MODEL)
    raise SystemExit(1)
if not GEN.exists():
    print('PDF gerado não encontrado:', GEN)
    raise SystemExit(1)

# Render settings: 300 DPI => zoom = 300/72
zoom = 300.0 / 72.0
mat = fitz.Matrix(zoom, zoom)

def render_first_page(pdf_path, out_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
    img.save(out_path)
    return img

model_img = render_first_page(MODEL, OUT / 'model_page1.png')
gen_img = render_first_page(GEN, OUT / 'gen_page1.png')

# Ensure same size
print('Model size:', model_img.size, 'Generated size:', gen_img.size)
if model_img.size != gen_img.size:
    # Resize generated to model size using high-quality resampling
    gen_img = gen_img.resize(model_img.size, Image.LANCZOS)
    gen_img.save(OUT / 'gen_page1_resized.png')

# Compute difference
diff = ImageChops.difference(model_img, gen_img)
# Save diff image
diff_path = OUT / 'diff_page1.png'
diff.save(diff_path)

# Count non-zero pixels
gray = diff.convert('L')
# threshold to binary
bw = gray.point(lambda p: 255 if p > 10 else 0)
nonzero = 0
px = bw.load()
width, height = bw.size
for y in range(height):
    for x in range(width):
        if px[x, y] != 0:
            nonzero += 1

total = width * height
percent = (nonzero / total) * 100

print(f'Diff image saved: {diff_path}')
print(f'Non-matching pixels: {nonzero} / {total} ({percent:.4f}%)')

# If difference exists, also provide bounding box of changes
bbox = diff.getbbox()
print('Bounding box of differences:', bbox)
if bbox:
    # crop and save zoomed diff for inspection
    crop = diff.crop(bbox)
    zoomed = crop.resize((crop.width*2, crop.height*2), Image.NEAREST)
    zoomed.save(OUT / 'diff_zoomed.png')
    print('Saved zoomed diff: tools/pixel_diff_out/diff_zoomed.png')

print('Done')
