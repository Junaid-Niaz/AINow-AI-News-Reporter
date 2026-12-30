import streamlit as st
from src.news_collector import collect_news
from src.news_processor import filter_ai_news, search_articles, categorize_article
from src.storage import load_articles, save_articles

st.set_page_config(page_title="AINow | AI News Reporter", page_icon="📰", layout="wide")
st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#edf7fb,#f5f8fc)}
.block-container{max-width:1150px;padding-top:2rem}
.hero{background:white;border:1px solid #dceaf2;border-radius:20px;padding:26px 30px;margin-bottom:18px}
.hero h1{color:#102b46;margin:0;font-size:2.3rem}
.hero p{color:#527086;margin:8px 0 0}
.article{background:white;border:1px solid #deebf2;border-radius:14px;padding:18px;margin:10px 0}
.article h3{color:#12324c;margin:0 0 8px;font-size:1.08rem}
.meta{color:#6b8292;font-size:.82rem}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>AINow <span style="color:#16a6b5">●</span></h1><p>Your simple window into the latest developments in artificial intelligence.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("AINow controls")
    st.caption("Free public RSS news search. No API key required.")
    query = st.text_input("News topic", "artificial intelligence")
    refresh = st.button("↻ Fetch latest news", type="primary", use_container_width=True)
    st.divider()
    st.caption("Articles are stored locally in data/news.json.")

if "articles" not in st.session_state:
    st.session_state.articles = load_articles()

if refresh:
    with st.spinner("Collecting news..."):
        fetched, errors = collect_news(query)
        if fetched:
            st.session_state.articles = filter_ai_news(fetched)
            save_articles(st.session_state.articles)
            st.success(f"Fetched {len(st.session_state.articles)} AI-related articles.")
        else:
            st.warning("No fresh articles retrieved. Showing previously saved articles.")
        if errors:
            with st.expander("Source status"):
                for error in errors:
                    st.write("• " + error)

articles = st.session_state.articles
if not articles:
    st.info("No articles saved yet. Fetch latest news from the sidebar.")
    st.stop()

categories = ["All"] + sorted({categorize_article(a) for a in articles})
c1, c2, c3 = st.columns([2, 1, 1])
with c1: term = st.text_input("Search articles", placeholder="Search titles and summaries...")
with c2: category = st.selectbox("Category", categories)
with c3: st.metric("Saved articles", len(articles))

visible = search_articles(articles, term)
if category != "All":
    visible = [a for a in visible if categorize_article(a) == category]
st.subheader("Latest AI news")
st.caption(f"Showing {len(visible)} article(s). Open the original publisher link to read more.")
if not visible:
    st.warning("No articles match your search or category.")
for a in visible:
    title = a.get("title", "Untitled article")
    summary = a.get("summary", "No summary available.")
    link = a.get("link", "#")
    st.markdown(f'<div class="article"><div class="meta">{categorize_article(a)} · {a.get("source","Unknown source")} · {a.get("published","Date unavailable")}</div><h3>{title}</h3><p>{summary[:420]}</p><a href="{link}" target="_blank">Read original article ↗</a></div>', unsafe_allow_html=True)
st.divider()
st.caption("Educational course project. News content belongs to its original publishers.")
