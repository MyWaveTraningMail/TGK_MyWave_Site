import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from app import create_app
from flask import current_app

app = create_app()

with app.app_context():
    from app.services.google import get_google_services
    try:
        get_google_services()
        print('Google services initialized (unexpected)')
    except Exception as e:
        print('Expected failure when no valid service_account.json is present:')
        print(e)
