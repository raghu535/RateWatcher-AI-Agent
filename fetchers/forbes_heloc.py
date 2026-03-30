import requests
from bs4 import BeautifulSoup
from datetime import date

def fetch(params):
    url = "https://www.forbes.com/advisor/home-equity/best-heloc-rates/"
    r = requests.get(url, timeout=20, headers={"User-Agent":"Mozilla/5.0"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    results = []
    # Try to find an "average HELOC rate" mention near the top
    para = soup.find(["p","div"], string=lambda s: s and "HELOC" in s and "%" in s)
    rate = None
    if para:
        # crude parse: find first number with %
        import re
        m = re.search(r"(\d+\.\d+)%", para.get_text(" ", strip=True))
        if m:
            rate = float(m.group(1))
    results.append({
        "source":"forbes",
        "market":"US",
        "product":"HELOC avg",
        "rate": rate,
        "apr": None,
        "headline": "Forbes HELOC page snapshot",
        "link": url,
        "asof": str(date.today())
    })
    return results