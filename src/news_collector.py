
"""Collect AI news and resolve Google News links to publisher URLs."""

from datetime import datetime, timezone
from urllib.parse import quote_plus

import requests
import feedparser
from googlenewsdecoder import gnewsdecoder

from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse


class ArticleImageParser(HTMLParser):
    """Find the main image from publisher HTML metadata."""

    def __init__(self):
        super().__init__()
        self.image_url = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag.lower() == "meta":
            key = (
                attrs.get("property", "")
                or attrs.get("name", "")
            ).lower()

            if key in ("og:image", "twitter:image"):
                self.image_url = attrs.get("content", "")
        
        elif tag.lower() == "img" and not self.image_url:
            self.image_url = (
                attrs.get("src", "")
                or attrs.get("data-src", "")
            )


def get_article_image(entry, article_url):
    """Find an article image from RSS data or publisher metadata."""

    # 1. Check RSS media thumbnail.
    for item in entry.get("media_thumbnail", []):
        image = item.get("url")
        if image:
            return image

    # 2. Check RSS media content.
    for item in entry.get("media_content", []):
        image = item.get("url")
        if image:
            return image

    # 3. Check RSS image enclosure.
    for item in entry.get("links", []):
        if item.get("type", "").startswith("image/"):
            if item.get("href"):
                return item["href"]

    # 4. Try publisher page metadata.
    if not article_url.startswith(("http://", "https://")):
        return ""

    if "news.google.com" in urlparse(article_url).netloc:
        return ""

    try:
        response = requests.get(
            article_url,
            timeout=5,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        parser = ArticleImageParser()
        parser.feed(response.text)

        if parser.image_url:
            return urljoin(article_url, parser.image_url)

    except requests.RequestException:
        pass

    except Exception:
        pass

    return ""



RSS_URL = (
    "https://news.google.com/rss/search"
    "?q={query}&hl=en-US&gl=US&ceid=US:en"
)


def collect_news(query="artificial intelligence", limit=15, timeout=15):
    articles = []
    errors = []

    try:
        url = RSS_URL.format(query=quote_plus(query))

        response = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0 AINow/1.0"}
        )
        response.raise_for_status()

        feed = feedparser.parse(response.content)

        if getattr(feed, "bozo", False) and not feed.entries:
            raise ValueError("RSS response could not be parsed.")

        entries = feed.entries[:limit]

        # First collect valid RSS entries.
        valid_entries = []

        for entry in entries:
            title = (entry.get("title") or "").strip()
            google_link = (entry.get("link") or "").strip()

            if title and google_link:
                valid_entries.append((entry, title, google_link))

        # Resolve Google News links in one batch.
        google_links = [item[2] for item in valid_entries]
        decoded_results = []

        if google_links:
            try:
                decoded_results = gnewsdecoder(
                    google_links,
                    interval=0.2,
                    timeout=timeout
                )
            except Exception as exc:
                errors.append(f"Article link resolution failed: {exc}")

        # Match decoded links with their original entries.
        for index, (entry, title, google_link) in enumerate(valid_entries):

            article_link = google_link

            if index < len(decoded_results):
                result = decoded_results[index]

                if result.get("success") and result.get("decoded_url"):
                    article_link = result["decoded_url"]

            source_info = entry.get("source", {})

            articles.append({
                "title": title,
                "link": article_link,
                "image_url": get_article_image(entry, article_link),
                "summary": entry.get("summary", ""),
                "source": source_info.get(
                    "title", "Google News RSS"
                ) or "Google News RSS",
                "published": entry.get(
                    "published", "Date unavailable"
                ),
                "collected_at": datetime.now(
                    timezone.utc
                ).isoformat()
            })

    except requests.RequestException as exc:
        errors.append(f"Network/source error: {exc}")

    except (ValueError, TypeError, AttributeError) as exc:
        errors.append(f"Feed processing error: {exc}")

    return articles, errors
