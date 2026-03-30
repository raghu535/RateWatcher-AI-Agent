import feedparser
from datetime import date
import re

# Mortgage News Daily: parse headline numbers if present.
FEED = "https://www.mortgagenewsdaily.com/rss/mortgage-rates"

def fetch(params):
    d = feedparser.parse(FEED)
    results = []
    for e in d.entries[:5]:
        title = e.get("title","")
        link = e.get("link")
        # crude parse for 30yr fixed numbers in titles
        m = re.search(r"30[- ]?year fixed[^\d]*(\d+\.\d+)%", title, re.I)
        rate = float(m.group(1)) if m else None
        results.append({
            "source":"mortgagenewsdaily",
            "market":"US",
            "product":"30y fixed",
            "rate": rate if rate else None,
            "apr": None,
            "headline": title,
            "link": link,
            "asof": str(date.today())
        })
    return results