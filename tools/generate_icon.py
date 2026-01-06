"""
Gera um arquivo .ico a partir do logo (templates/image.png) usando Pillow.
Uso: python tools/generate_icon.py
Gera: templates/icon.ico
"""
from PIL import Image
import os

ROOT = os.path.dirname(os.path.dirname(__file__))
TEMPLATES = os.path.join(ROOT, 'templates')
SRC = os.path.join(TEMPLATES, 'image.png')
OUT = os.path.join(TEMPLATES, 'icon.ico')

if not os.path.exists(SRC):
    print('Arquivo de logo não encontrado em', SRC)
    print('Coloque seu logo em templates/image.png e rode novamente.')
    raise SystemExit(1)

with Image.open(SRC) as im:
    # Garante proporção quadrada: redimensiona mantendo aspecto e preenche com transparência se necessário
    size = (256, 256)
    im = im.convert('RGBA')
    im.thumbnail(size, Image.LANCZOS)

    # Cria um canvas quadrado e cola o logo centralizado
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    w, h = im.size
    canvas.paste(im, ((size[0]-w)//2, (size[1]-h)//2), im)

    # Salva como .ico (Pillow aceita múltiplos tamanhos)
    canvas.save(OUT, format='ICO', sizes=[(256,256), (128,128), (64,64), (48,48), (32,32), (16,16)])

print('Icon criado em:', OUT)