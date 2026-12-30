"""JSON persistence with safe handling of missing or invalid files."""
import json
from pathlib import Path
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "news.json"
def load_articles(path=DATA_FILE):
    try:
        path = Path(path)
        if not path.exists(): return []
        with path.open(encoding="utf-8") as f: data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []
def save_articles(articles, path=DATA_FILE):
    try:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f: json.dump(articles, f, indent=2, ensure_ascii=False)
        return True
    except (OSError, TypeError):
        return False
