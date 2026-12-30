# AINow — AI News Reporter

AINow is a beginner-friendly Python course project. It collects AI-related news through a free public RSS search feed, filters and categorizes articles, and stores article metadata locally in JSON.

## Features
- Free Google News public RSS search; no API key required.
- Keyword-based AI filtering and categorization.
- Search article titles and summaries.
- JSON persistence in `data/news.json`.
- Handles network, feed, and JSON file errors.
- Streamlit dashboard with links to original publishers.

## Requirements
Python 3.9+ and an internet connection to fetch fresh news.

## Install
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```powershell
streamlit run app.py
```
Enter a topic in the sidebar and click **Fetch latest news**. Saved articles remain available locally when the source is unavailable.

## Tests
```powershell
python -m unittest discover -s tests -v
```

## Structure
`app.py` is the Streamlit interface. `src/news_collector.py` retrieves RSS entries, `news_processor.py` filters/searches/categorizes, `storage.py` reads and writes JSON, and `report_generator.py` creates a simple text report.

## Limitations
News availability depends on the public RSS service and internet access. Keyword classification is rule-based and may miss or misclassify articles. AINow stores RSS-provided metadata and summaries; it does not reproduce full publisher articles or claim to generate AI summaries.

## GitHub
If this folder is already cloned from your empty GitHub repository:
```bash
git add .
git commit -m "Build AINow AI News Reporter MVP"
git push
```
If it is not cloned, add your own repository remote before pushing.
