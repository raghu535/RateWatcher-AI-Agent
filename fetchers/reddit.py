import feedparser
from datetime import date
import re

# Reddit subreddit RSS fetcher with numeric rate extraction.
# params: { "subreddit": "Mortgages" }
def fetch(params):
    sub = params.get("subreddit", "Mortgages").strip("/ ")
    feed_url = f"https://www.reddit.com/r/{sub}/.rss"
    d = feedparser.parse(feed_url)
    results = []
    for e in d.entries[:25]:
        title = e.get("title","")
        link = e.get("link")
        text = title + " " + getattr(e, "summary", "")
        # Extract up to 3 percentages, use the minimum as best quoted rate
        rates = re.findall(r"(\d+\.\d+)\s*%+", text)
        rate = None
        if rates:
            try:
                rate = min(float(x) for x in rates[:3])
            except Exception:
                rate = None
        results.append({
            "source":"reddit",
            "market":"US",
            "product":"discussion",
            "rate": rate,
            "apr": None,
            "headline": title,
            "link": link,
            "asof": str(date.today())
        })
    return results