
import hashlib
from datetime import datetime

import streamlit as st

from src.news_collector import collect_news
from src.news_processor import (
    filter_ai_news,
    search_articles,
    categorize_article,
    clean_html,
)
from src.storage import load_saved_articles, save_saved_articles


st.set_page_config(
    page_title="AINow | AI News Reporter",
    page_icon="📰",
    layout="wide",
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #edf7fb, #f5f8fc);
}
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}
.hero {
    background: white;
    border: 1px solid #dceaf2;
    border-radius: 20px;
    padding: 26px 30px;
    margin-bottom: 20px;
}
.hero h1 {
    color: #102b46;
    margin: 0;
    font-size: 2.4rem;
}
.hero p {
    color: #527086;
    margin-bottom: 0;
}
.article-card {
    background: white;
    border: 1px solid #deebf2;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE: Each visitor gets a fresh news feed
# --------------------------------------------------

if "feed_articles" not in st.session_state:
    st.session_state.feed_articles = []

if "fetch_errors" not in st.session_state:
    st.session_state.fetch_errors = []

if "last_fetched" not in st.session_state:
    st.session_state.last_fetched = None

if "saved_articles" not in st.session_state:
    st.session_state.saved_articles = load_saved_articles()

if "initialized" not in st.session_state:
    st.session_state.initialized = False


def fetch_latest_news(topic):
    """Fetch fresh articles for the current browser session."""
    with st.spinner("AINow is collecting the latest AI news..."):
        try:
            fetched, errors = collect_news(topic, limit=20)

            filtered = filter_ai_news(fetched)

            # Replace the current session feed.
            # Do not load old news.json data as a fallback.
            st.session_state.feed_articles = filtered
            st.session_state.fetch_errors = errors
            st.session_state.last_fetched = datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            )

            if filtered:
                st.success(
                    f"Successfully fetched {len(filtered)} fresh AI articles!"
                )
            else:
                st.warning(
                    "No fresh AI articles were returned. "
                    "Try another topic or refresh later."
                )

        except Exception as exc:
            st.session_state.feed_articles = []
            st.session_state.fetch_errors = [str(exc)]
            st.error(f"Unable to fetch news: {exc}")


def article_key(article):
    """Generate a stable unique key for an article."""
    value = article.get("link") or article.get("title", "")
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


def save_one_article(article):
    """Save an article only after the user clicks Save."""
    saved = st.session_state.saved_articles

    key = article_key(article)

    existing_keys = {article_key(item) for item in saved}

    if key in existing_keys:
        return False

    updated = saved + [article]

    if save_saved_articles(updated):
        st.session_state.saved_articles = updated
        return True

    return False



def render_article(article, location):
    """Display a news article with its image and actions."""

    title = article.get("title", "Untitled article")
    summary = clean_html(article.get("summary", ""))
    link = article.get("link", "")
    source = article.get("source", "Unknown source")
    published = article.get("published", "Date unavailable")
    category = categorize_article(article)

    st.markdown('<div class="article-card">', unsafe_allow_html=True)

    # Article image at the top
    image_url = article.get("image_url", "")

    if image_url and image_url.startswith(("http://", "https://")):
        try:
            st.image(image_url, use_container_width=True)
        except Exception:
            st.caption("Article image unavailable")

    # Headline and article information
    st.caption(f"{category} · {source} · {published}")
    st.markdown(f"### {title}")

    if summary:
        st.write(summary[:500])

    col1, col2 = st.columns([1, 1])

    with col1:
        if link and link.startswith(("http://", "https://")):
            st.link_button(
                "Read article ↗",
                link,
                use_container_width=True,
            )
        else:
            st.caption("Article link unavailable")

    with col2:
        key = article_key(article)

        saved_keys = {
            article_key(item)
            for item in st.session_state.saved_articles
        }

        if location == "latest":
            if key in saved_keys:
                st.caption("✓ Already saved")
            elif st.button("＋ Save article", key=f"save_{key}"):
                if save_one_article(article):
                    st.toast("Article saved successfully!")
                    st.rerun()
                else:
                    st.error("Unable to save article.")

        elif location == "saved":
            if st.button("Remove saved article", key=f"remove_{key}"):
                updated = [
                    item
                    for item in st.session_state.saved_articles
                    if article_key(item) != key
                ]

                if save_saved_articles(updated):
                    st.session_state.saved_articles = updated
                    st.toast("Article removed.")
                    st.rerun()
                else:
                    st.error("Unable to remove article.")

    st.markdown("</div>", unsafe_allow_html=True)
    st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.header("📰 AINow Controls")
    st.caption("Your window into artificial intelligence.")

    topic = st.text_input(
        "News topic",
        value="artificial intelligence",
    )

    refresh = st.button(
        "↻ Fetch latest news",
        type="primary",
        use_container_width=True,
    )

    st.divider()

    st.metric(
        "Current session articles",
        len(st.session_state.feed_articles),
    )

    st.metric(
        "Saved articles",
        len(st.session_state.saved_articles),
    )

    st.caption(
        "Fresh news is loaded separately for each browser session."
    )


# --------------------------------------------------
# AUTOMATIC FIRST FETCH
# --------------------------------------------------

if not st.session_state.initialized:
    st.session_state.initialized = True
    fetch_latest_news("artificial intelligence")

if refresh:
    if topic.strip():
        fetch_latest_news(topic.strip())
    else:
        st.warning("Please enter a news topic.")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>AINow <span style="color:#16a6b5">●</span></h1>
    <p>
        Discover the latest developments in Artificial Intelligence.
        Explore, learn, and save the stories that matter.
    </p>
</div>
""", unsafe_allow_html=True)


if st.session_state.last_fetched:
    st.caption(f"Last updated: {st.session_state.last_fetched}")


# --------------------------------------------------
# TABS
# --------------------------------------------------

latest_tab, saved_tab = st.tabs([
    "🌐 Latest News",
    "🔖 My Saved Articles",
])


with latest_tab:
    articles = st.session_state.feed_articles

    if st.session_state.fetch_errors:
        with st.expander("News source status"):
            for error in st.session_state.fetch_errors:
                st.write(error)

    if not articles:
        st.info(
            "No fresh articles are currently available. "
            "Try refreshing or changing your topic."
        )

    else:
        col1, col2 = st.columns([2, 1])

        with col1:
            term = st.text_input(
                "Search news",
                placeholder="Search titles or summaries...",
                key="latest_search",
            )

        categories = [
            "All",
            *sorted({categorize_article(a) for a in articles}),
        ]

        with col2:
            category = st.selectbox(
                "Filter category",
                categories,
                key="latest_category",
            )

        visible = search_articles(articles, term)

        if category != "All":
            visible = [
                article for article in visible
                if categorize_article(article) == category
            ]

        st.subheader(f"Latest AI News ({len(visible)})")

        for article in visible:
            render_article(article, "latest")


with saved_tab:
    st.subheader("🔖 My Saved Articles")

    saved = st.session_state.saved_articles

    st.caption(
        "Your explicitly saved articles are stored in data/new.json. "
        "On a shared public deployment, this collection is shared "
        "by visitors using the same server."
    )

    if not saved:
        st.info(
            "You haven't saved any articles yet. "
            "Visit Latest News and click Save article."
        )

    else:
        st.write(f"Total saved articles: **{len(saved)}**")

        for article in reversed(saved):
            render_article(article, "saved")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AINow | Educational Python for AI project. "
    "News content belongs to its respective publishers."
)
