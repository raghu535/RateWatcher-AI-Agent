import requests
from bs4 import BeautifulSoup
from datetime import date

# Lightweight scraper for Bankrate California mortgage rates page.
# This may need updates if the page structure changes.
def fetch(params):
    market = params.get("market","CA")
    url = "https://www.bankrate.com/mortgages/mortgage-rates/california/"
    r = requests.get(url, timeout=20, headers={"User-Agent":"Mozilla/5.0"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")

    # Very simple parsing: look for table rows that mention 30-year fixed, 15-year fixed, 7/6 ARM
    results = []
    rows = soup.select("table tr")
    for tr in rows:
        tds = [td.get_text(strip=True) for td in tr.find_all("td")]
        if len(tds) >= 2:
            name = tds[0].lower()
            rate_text = tds[1].replace('%','').strip()
            try:
                rate = float(rate_text)
            except: 
                continue
            if "30-year fixed" in name:
                product = "30y fixed"
            elif "15-year fixed" in name:
                product = "15y fixed"
            elif "7/6 arm" in name or "7-6 arm" in name:
                product = "7/6 ARM"
            else:
                continue
            results.append({
                "source":"bankrate",
                "market": market,
                "product": product,
                "rate": rate,
                "apr": None,
                "headline": None,
                "link": url,
                "asof": str(date.today())
            })
    return results