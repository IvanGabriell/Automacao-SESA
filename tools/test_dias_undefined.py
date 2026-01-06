import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from controllers.pdf_controller import PDFController
from datetime import datetime

dados = {'nup':'X','lotacao':'L','mes_referencia':'Janeiro','municipios':'Fortaleza','data_doc':'15/01/2025'}
servs = [
    {'nome':'Sem Dias','matricula':'0000','cargo':'Cargo','nivel':'A','qte':1.0,'valor_unitario':137.78,'valor_total':137.78},
]
pc = PDFController()
path = pc.generate(dados, servs)
print('PDF gerado em', path)
