"""
Teste rápido para validar a lógica que determina o texto de DIAS no PDF.
Executar: python tools/test_dias_logic.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from controllers.pdf_controller import PDFController

pc = PDFController()

cases = [
    ({'nome':'Sem Dias','qte':1.0}, '16, 17.'),
    ({'nome':'Dia Simples','qte':0.5,'dias_formatado':'16.'}, '16.'),
    ({'nome':'Range Dias','qte':1.5,'dias_formatado':'8, 9, 10.'}, '8, 9, 10.'),
    ({'nome':'Editado','qte':2.0,'dias_editados':'01-03.'}, '01-03.'),
    ({'nome':'Lista Dias','qte':2.0,'dias':['16','17','18']}, '16, 17, 18'),
    ({'nome':'None Dias','qte':0,'dias':None}, 'A DEFINIR'),
]

failed = []
for s, expected in cases:
    got = pc._texto_dias_para_servidor(s)
    print(f"Teste: {s['nome']}: esperado={expected!r} got={got!r}")
    if got != expected:
        failed.append((s, expected, got))

if failed:
    print("\nFalhas detectadas:")
    for s, exp, got in failed:
        print(f"  - {s['nome']}: esperado={exp!r} got={got!r}")
    raise SystemExit(1)
else:
    print("\nTodos os testes passaram com sucesso!")
