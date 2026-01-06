from openpyxl import Workbook
from pathlib import Path
p = Path('tools/test_batch.xlsx')
wb = Workbook()
ws = wb.active
# Header
ws.append(['', 'MATRÍCULA', '', 'NOME DO(A) SERVIDOR(A)', 'CARGO / FUNÇÃO', 'NÍVEL', 'QTE', 'VALOR UNITÁRIO', 'DIAS'])
# Fill up to row 15
for i in range(2,16):
    ws.append(['']*9)
# Add a realistic row at row 16
ws.append(['', '123456', '', 'Carla Cristina Fonteles Barroso', 'Secretária Executiva de Planejamento e Gestão Interna', 'II', 1, 137.78, '02, 05'])
wb.save(p)
print('Created', p.resolve())
