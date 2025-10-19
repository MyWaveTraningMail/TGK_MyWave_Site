import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

try:
    from app import create_app
except Exception as e:
    print('ERR import create_app:', e)
    raise

app = create_app()

with app.test_client() as c:
    r = c.get('/calculator')
    print('GET /calculator =>', r.status_code)
    if r.status_code == 200:
        txt = r.get_data(as_text=True)
        print('OK: length', len(txt))
        print('Snippet:\n', txt[:400])
    else:
        print('Body:\n', r.get_data(as_text=True))
