import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from views.main_window_ctk import App
import os, json

cfg_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config_gerador_sesa.json')
print('Config before:', open(cfg_path).read())

app = App()
print('Initial theme:', app.config_data.get('theme'))
# toggle
app.theme_switch_var.set(not app.theme_switch_var.get())
app._on_theme_switch()
print('After toggle theme in memory:', app.config_data.get('theme'))
print('Config after:', open(cfg_path).read())

# Banner was intentionally removed; apenas confirmamos que o app iniciou sem erro
print('Footer banner removed or not present (expected).')
# Conferir se as barras do header foram desenhadas e se as tags da tabela estão de acordo
print('Header canvas present:', hasattr(app, 'header_canvas') and app.header_canvas.winfo_exists())
try:
    even_tag = app.tree.tag_configure('even')
    print('Tree even tag background:', even_tag)
except Exception as e:
    print('Could not read tree tags:', e)

try:
    app.destroy()
except:
    pass
