"""Gera um PDF usando importlib para carregar o controller sem riscos de side-effects do package import."""
import importlib.util
from pathlib import Path
import os, sys

ROOT = os.path.dirname(os.path.dirname(__file__))
# garante que o diretório raiz esteja no path para imports locais (utils, etc.)
sys.path.insert(0, ROOT)

spec = importlib.util.spec_from_file_location('pdf_controller', os.path.join(ROOT, 'controllers', 'pdf_controller.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
PDFController = mod.PDFController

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