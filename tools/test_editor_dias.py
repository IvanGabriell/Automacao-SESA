"""
Testes para a função parse_dias_input usada pelo editor.
Executar: python tools/test_editor_dias.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.helpers import parse_dias_input

cases = [
    ('13, 26, 8, 11', (4*0.5, '13, 26, 8, 11.')),
    ('11 dias', (0.5, '11.')),
    ('08-09', (0.5 + (2-1)*1.0, '08-09.')),
    ('16,17', (2*0.5, '16, 17.')),
    ('3', (0.5, '3.')),
]

failed = []
for entrada, expected in cases:
    try:
        got = parse_dias_input(entrada)
        print(f"Entrada: {entrada!r} -> esperado={expected!r} got={got!r}")
        if got != expected:
            failed.append((entrada, expected, got))
    except Exception as e:
        failed.append((entrada, expected, f"EXCEPTION: {e}"))

# Testes que devem falhar
bad_cases = ['abc', '40', '08-05', '11diasx']
for b in bad_cases:
    try:
        parse_dias_input(b)
        failed.append((b, 'DEVERIA_FALHAR', 'PASSOU'))
    except Exception as e:
        print(f"Entrada inválida correta: {b!r} -> {e}")

if failed:
    print('\nFalhas detectadas:')
    for f in failed:
        print(' ', f)
    raise SystemExit(1)
else:
    print('\nTodos os testes do editor passaram com sucesso!')
