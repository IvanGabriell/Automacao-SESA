from controllers.pdf_controller import PDFController
from pathlib import Path

p = PDFController()

dados = {
    'nup':'24001.082890/2025-84',
    'lotacao':'COORDENADORIA REGIONAL DE SAUDE',
    'municipios':'Quixadá, Boa Viagem',
    'mes_referencia':'Dezembro',
    'data_doc':'23/12/2025',
    'assinante_nome':'CARLA CRISTINA FONTELES BARROSO',
    'assinante_cargo':'SECRETÁRIA EXECUTIVA DE PLANEJAMENTO E GESTÃO INTERNA'
}
serv = [{'nome':'IVAN GABRIEL ALMEIDA LINS','matricula':'123','cargo':'TESTE','nivel':'II','qte':1.0,'valor_unitario':100.0,'valor_total':100.0,'dias':'08-09'}]

fn = p.generate(dados, serv)
print('PDF gerado:', fn)
print('Exists:', Path(fn).exists())
