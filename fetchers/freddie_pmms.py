import feedparser
from datetime import date

# Freddie Mac PMMS weekly feed (national averages)
FEED = "https://www.freddiemac.com/pmms/rss"

def fetch(params):
    d = feedparser.parse(FEED)
    results = []
    # Only the latest entry is usually needed
    if d.entries:
        title = d.entries[0].get("title","")
        link = d.entries[0].get("link")
        results.append({
            "source":"freddie_pmms",
            "market":"US",
            "product":"PMMS",
            "rate": None,
            "apr": None,
            "headline": title,
            "link": link,
            "asof": str(date.today())
        })
    return results