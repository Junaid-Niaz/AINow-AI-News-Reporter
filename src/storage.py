
"""JSON storage utilities for AINow."""

import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

DATA_FILE = DATA_DIR / "news.json"
SAVED_FILE = DATA_DIR / "new.json"


def load_articles(path=DATA_FILE):
    """Load a JSON list from a given path."""
    try:
        path = Path(path)

        if not path.exists():
            return []

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (OSError, json.JSONDecodeError):
        return []


def save_articles(articles, path=DATA_FILE):
    """Save a JSON list to a given path."""
    try:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                articles,
                file,
                indent=2,
                ensure_ascii=False,
            )

        return True

    except (OSError, TypeError):
        return False


def load_saved_articles():
    """Load user-selected saved articles from new.json."""
    return load_articles(SAVED_FILE)


def save_saved_articles(articles):
    """Persist user-selected saved articles to new.json."""
    return save_articles(articles, SAVED_FILE)

