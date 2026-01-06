import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from models.excel_reader import ExcelReader

er = ExcelReader()
# Reuse the test workbook created by previous script
from openpyxl import Workbook
wb = Workbook()
ws = wb.active
ws.cell(row=15, column=8, value='DIAS')
ws.cell(row=25, column=2, value='0001')
ws.cell(row=25, column=4, value='Joao Silva')
ws.cell(row=25, column=8, value='16')
path = 'tools/tmp_conv_test.xlsx'
wb.save(path)

servs, periodo = er.read(path)
print('Raw servs from ExcelReader:')
for s in servs:
    print(s)

# Simulate the conversion in MainWindow
servidores_convertidos = []
for s in servs:
    servidores_convertidos.append({
        'nome': s.get('nome', ''),
        'matricula': s.get('matricula', ''),
        'cargo': s.get('cargo', ''),
        'nivel': s.get('nivel', ''),
        'qte': float(s.get('qte', 0)),
        'valor_unitario': float(s.get('valor_unitario', er.valor_padrao)),
        'valor_total': float(s.get('valor_total', 0)),
        'dias': s.get('dias', ''),
        'dias_formatado': s.get('dias_formatado',''),
        'dias_editados': s.get('dias_editados',''),
        'cpf': s.get('cpf', '')
    })

print('\nConverted servers for Editor:')
for s in servidores_convertidos:
    print(s)

os.remove(path)
