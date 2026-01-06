import sys
import traceback
from importlib import import_module

TESTS = [
    'Tests.test_pdf_naming',
    'Tests.test_theme_toggle'
]

failed = 0

for t in TESTS:
    try:
        print(f"Running {t}...")
        mod = import_module(t)
        # Executa funções que começam com 'test_'
        for name in dir(mod):
            if name.startswith('test_'):
                fn = getattr(mod, name)
                try:
                    fn()
                    print(f"  OK: {name}")
                except AssertionError as e:
                    print(f"  FAIL: {name} -> {e}")
                    failed += 1
                except Exception as e:
                    print(f"  ERROR: {name} -> {e}")
                    traceback.print_exc()
                    failed += 1
    except Exception as e:
        print(f"Could not import {t}: {e}")
        traceback.print_exc()
        failed += 1

if failed:
    print(f"\n{failed} test(s) failed.")
    sys.exit(1)
else:
    print("\nAll tests passed.")
    sys.exit(0)
