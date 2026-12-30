"""Collect news from Google News public RSS search."""
from datetime import datetime, timezone
from urllib.parse import quote_plus
import requests
import feedparser

RSS_URL = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

def collect_news(query="artificial intelligence", limit=40, timeout=15):
    articles, errors = [], []
    try:
        url = RSS_URL.format(query=quote_plus(query))
        response = requests.get(url, timeout=timeout, headers={"User-Agent": "AINowStudentProject/1.0"})
        response.raise_for_status()
        feed = feedparser.parse(response.content)
        if getattr(feed, "bozo", False) and not feed.entries:
            raise ValueError("RSS response could not be parsed.")
        for entry in feed.entries[:limit]:
            title, link = (entry.get("title") or "").strip(), (entry.get("link") or "").strip()
            if not title or not link:
                continue
            articles.append({
                "title": title, "link": link,
                "summary": entry.get("summary", ""),
                "source": entry.get("source", {}).get("title", "Google News RSS") or "Google News RSS",
                "published": entry.get("published", "Date unavailable"),
                "collected_at": datetime.now(timezone.utc).isoformat()
            })
    except requests.RequestException as exc:
        errors.append(f"Network/source error: {exc}")
    except (ValueError, TypeError, AttributeError) as exc:
        errors.append(f"Feed processing error: {exc}")
    return articles, errors
