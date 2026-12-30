"""Keyword-based filtering, search, and categorization."""
AI_KEYWORDS = ("artificial intelligence", "ai ", "machine learning", "deep learning",
               "large language model", "llm", "generative ai", "chatgpt", "openai",
               "google deepmind", "anthropic", "robotics", "computer vision")
CATEGORY_KEYWORDS = {
    "Generative AI": ("generative", "llm", "language model", "chatgpt", "openai", "anthropic"),
    "Research": ("research", "study", "paper", "benchmark", "model"),
    "Business": ("funding", "startup", "business", "company", "investment", "market"),
    "Robotics": ("robot", "robotics", "autonomous"),
    "Policy & Safety": ("policy", "regulation", "safety", "governance", "privacy")
}
def is_ai_related(article):
    text = f"{article.get('title','')} {article.get('summary','')}".lower()
    return any(k in text for k in AI_KEYWORDS)
def filter_ai_news(articles):
    return [a for a in articles if is_ai_related(a)]
def search_articles(articles, term):
    term = (term or "").strip().lower()
    return articles if not term else [a for a in articles if term in f"{a.get('title','')} {a.get('summary','')}".lower()]
def categorize_article(article):
    text = f"{article.get('title','')} {article.get('summary','')}".lower()
    for category, words in CATEGORY_KEYWORDS.items():
        if any(word in text for word in words):
            return category
    return "AI Updates"
