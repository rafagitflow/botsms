import json
import threading
from pathlib import Path

_lock = threading.Lock()
DB_PATH = Path(__file__).parent / 'data.json'

def _read_db():
    if not DB_PATH.exists():
        return {}
    with DB_PATH.open('r', encoding='utf-8') as f:
        return json.load(f)

def _write_db(data):
    with _lock:
        with DB_PATH.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(user_id):
    db = _read_db()
    return db.get(str(user_id), {})

def save_user(user_id, data):
    db = _read_db()
    db[str(user_id)] = data
    _write_db(db)

def add_history(user_id, record):
    user = get_user(user_id)
    hist = user.get('history', [])
    hist.append(record)
    user['history'] = hist
    save_user(user_id, user)
