
"""Clean, filter, search, and categorize AI news."""

from html.parser import HTMLParser
from html import unescape


AI_KEYWORDS = (
    "artificial intelligence", "ai ", "machine learning",
    "deep learning", "large language model", "llm",
    "generative ai", "chatgpt", "openai",
    "google deepmind", "anthropic", "robotics",
    "computer vision"
)

CATEGORY_KEYWORDS = {
    "Generative AI": (
        "generative", "llm", "language model",
        "chatgpt", "openai", "anthropic"
    ),
    "Research": ("research", "study", "paper", "benchmark", "model"),
    "Business": ("funding", "startup", "business", "company", "investment", "market"),
    "Robotics": ("robot", "robotics", "autonomous"),
    "Policy & Safety": ("policy", "regulation", "safety", "governance", "privacy")
}


class HTMLTextExtractor(HTMLParser):
    """Extract readable text from HTML without displaying markup."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ("script", "style"):
            self.hidden_depth += 1
        elif tag.lower() in ("p", "div", "br", "li"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag.lower() in ("script", "style") and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag.lower() in ("p", "div", "li"):
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)


def clean_html(value):
    """Convert HTML descriptions into clean readable text."""
    if not value:
        return ""

    parser = HTMLTextExtractor()

    try:
        parser.feed(str(value))
        parser.close()
        text = " ".join(parser.parts)
    except Exception:
        text = str(value)

    return " ".join(unescape(text).split())


def is_ai_related(article):
    title = article.get("title", "")
    summary = clean_html(article.get("summary", ""))

    text = f"{title} {summary}".lower()
    return any(keyword in text for keyword in AI_KEYWORDS)


def filter_ai_news(articles):
    return [article for article in articles if is_ai_related(article)]


def search_articles(articles, term):
    term = (term or "").strip().lower()

    if not term:
        return articles

    return [
        article for article in articles
        if term in (
            f"{article.get('title', '')} "
            f"{clean_html(article.get('summary', ''))}"
        ).lower()
    ]


def categorize_article(article):
    text = (
        f"{article.get('title', '')} "
        f"{clean_html(article.get('summary', ''))}"
    ).lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(word in text for word in keywords):
            return category

    return "AI Updates"

