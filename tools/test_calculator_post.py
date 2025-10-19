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
    # Prefer requesting CSRF token endpoint which sets cookie and returns token
    csrf_token = None
    try:
        csrf_resp = c.get('/api/csrf-token')
        print('DEBUG: /api/csrf-token ->', csrf_resp.status_code)
        jsond = csrf_resp.get_json() or {}
        csrf_token = jsond.get('csrf_token')
        print('DEBUG: obtained csrf_token length=', len(csrf_token) if csrf_token else None)
    except Exception as e:
        print('DEBUG: failed to fetch /api/csrf-token', e)

    r = c.get('/calculator/')
    print('GET /calculator =>', r.status_code)
    if r.status_code == 200:
        print('GET length', len(r.get_data(as_text=True)))
    else:
        print('GET body:', r.get_data(as_text=True)[:400])

    post_data = {'zone': 'center', 'package': 'base', 'days': 2, 'participants': 2}
    if csrf_token:
        post_data['csrf_token'] = csrf_token
    else:
        # fallback: try to extract from rendered form
        import re
        html = r.get_data(as_text=True)
        m = re.search(r'name="csrf_token" value="([^"]+)"', html)
        if m:
            post_data['csrf_token'] = m.group(1)
        else:
            print('WARNING: no csrf token available; POST may fail')

    resp2 = c.post('/calculator/', data=post_data)
    print('POST /calculator =>', resp2.status_code)
    print('POST length', len(resp2.get_data(as_text=True)))
    print('POST snippet:', resp2.get_data(as_text=True)[:400])
