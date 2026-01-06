import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from models.excel_reader import ExcelReader
from openpyxl import Workbook

wb = Workbook()
ws = wb.active

# Create headers around rows 15-24 to ensure detection
ws.cell(row=15, column=4, value='Nome do Servidor')
ws.cell(row=15, column=8, value='DIAS')

# Add some rows starting from row 25
# Our reader expects matricula in column 2 and nome in column 4
rows = [
    ('0001', 'Joao Silva', '16'),
    ('0002', 'Maria Teste', '16, 17'),
    ('0003', 'Carlos Silva', '08-10'),
    ('0004', 'SemDia Teste', ''),
]
for i, r in enumerate(rows, start=25):
    matricula, nome, dias = r
    ws.cell(row=i, column=2, value=matricula)
    ws.cell(row=i, column=4, value=nome)
    ws.cell(row=i, column=8, value=dias)

path = 'tools/tmp_dias_test.xlsx'
if not os.path.exists('tools'):
    os.makedirs('tools')
wb.save(path)

er = ExcelReader()
servs = er._leitura_direta(ws)
print('Servidores lidos (via _leitura_direta):')
for s in servs:
    print(s)

# Agora testa o método público read para ver o comportamento completo
servs_all, periodo = er.read(path)
print('\nServidores lidos (via read):')
for s in servs_all:
    print(s)

os.remove(path)
