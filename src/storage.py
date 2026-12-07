import json
from pathlib import Path

DATA_DIR = Path("data")
MANDATES = DATA_DIR / "mandates.json"
TRANSACTIONS = DATA_DIR / "transactions.json"

def _load(path):
    DATA_DIR.mkdir(exist_ok=True)
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def _save(path, rows):
    DATA_DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

def load_records():
    return _load(MANDATES)

def save_record(record):
    rows = load_records()
    rows.append(record)
    _save(MANDATES, rows)

def load_transactions():
    return _load(TRANSACTIONS)

def save_transaction(transaction):
    rows = load_transactions()
    rows.append(transaction)
    _save(TRANSACTIONS, rows)
