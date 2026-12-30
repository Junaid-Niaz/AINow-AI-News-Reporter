"""Create a simple text report from collected articles."""
from datetime import datetime
def generate_report(articles):
    lines = ["AINow — AI News Report", f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
             f"Articles: {len(articles)}", "=" * 40, ""]
    for i, article in enumerate(articles, 1):
        lines += [f"{i}. {article.get('title','Untitled')}",
                  f"Source: {article.get('source','Unknown')}", f"Link: {article.get('link','')}", ""]
    return "\n".join(lines)
