import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from models.excel_reader import ExcelReader
from openpyxl import Workbook

cases = [
    ('DIAS', 15, 8, '16'),
    ('Diás', 12, 5, '16, 17'),
    ('DIÁRIAS', 20, 10, '08-09'),
    ('dia', 9, 6, '20'),
    ('PERIODO', 14, 7, '16, 17'),
    ('Período', 11, 9, '08 a 10')
]

for label, row_h, col_h, day_val in cases:
    wb = Workbook()
    ws = wb.active
    ws.cell(row=row_h, column=col_h, value=label)
    ws.cell(row=row_h+10, column=2, value='0001')
    ws.cell(row=row_h+10, column=4, value='Teste Caso')
    ws.cell(row=row_h+10, column=col_h, value=day_val)
    path = f'tools/tmp_header_{label}_{row_h}_{col_h}.xlsx'
    wb.save(path)

    er = ExcelReader()
    servs, periodo = er.read(path)
    print(f'Case: {label} @ r{row_h} c{col_h} -> found {len(servs)} servers')
    for s in servs:
        print('  dias:', s.get('dias'), 'dias_formatado:', s.get('dias_formatado'))
    os.remove(path)
