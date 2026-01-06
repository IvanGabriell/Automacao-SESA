import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from controllers.pdf_controller import PDFController
from datetime import datetime

pc = PDFController()

dados = {
    'nup':'2025.001',
    'lotacao':'Gerência de Testes',
    'mes_referencia':'Março',
    'municipios':'Fortaleza',
    'data_doc':'15/03/2025',
    'assinante_nome':'Teste Assinante',
    'assinante_cargo':'Cargo Teste'
}

servs = [
    {'nome':'Sem Dias','matricula':'0000','cargo':'Cargo Sem Dias','nivel':'A','qte':1.0,'valor_unitario':137.78,'valor_total':137.78},
    {'nome':'Dia Simples','matricula':'1111','cargo':'Cargo','nivel':'A','qte':0.5,'valor_unitario':137.78,'valor_total':68.89,'dias_formatado':'16.'},
    {'nome':'Range Dias','matricula':'2222','cargo':'Cargo','nivel':'B','qte':1.5,'valor_unitario':137.78,'valor_total':206.67,'dias_formatado':'8, 9, 10.'},
    {'nome':'Editado','matricula':'3333','cargo':'Cargo','nivel':'C','qte':2.0,'valor_unitario':137.78,'valor_total':275.56,'dias_editados':'01-03.'},
    {'nome':'Grande','matricula':'4444','cargo':'Cargo','nivel':'D','qte':2.5,'valor_unitario':137.78,'valor_total':344.45,'dias_formatado':'16, 17, 18, 19, 20.'},
]

# Gera PDFs individuais
for i, s in enumerate(servs, start=1):
    path = pc.generate(dados, [s])
    print(f'✅ PDF individual {i} gerado em: {path}')

# Gera um PDF combinado com todos os servidores
path_all = pc.generate(dados, servs)
print(f'✅ PDF combinado gerado em: {path_all}')
