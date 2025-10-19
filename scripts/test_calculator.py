from app import create_app

app = create_app()
client = app.test_client()
resp = client.get('/calculator/')
print('GET /calculator ->', resp.status_code)
# simple POST form
resp2 = client.post('/calculator/', data={'zone':'center','package':'base','days':2,'participants':2})
print('POST /calculator ->', resp2.status_code)
# print a small snippet of output HTML length
print('GET length:', len(resp.get_data(as_text=True)))
print('POST length:', len(resp2.get_data(as_text=True)))
