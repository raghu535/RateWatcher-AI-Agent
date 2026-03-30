import requests
from bs4 import BeautifulSoup
from datetime import date

def fetch(params):
    market = params.get("market","CA")
    url = "https://www.nerdwallet.com/mortgages/mortgage-rates/california"
    r = requests.get(url, timeout=20, headers={"User-Agent":"Mozilla/5.0"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    results = []
    # Heuristic: find cards with product names and rates
    for card in soup.select('[data-test="rateTableRow"]'):
        name = card.get_text(" ", strip=True).lower()
        rate_el = card.select_one('[data-test="rate"]')
        if not rate_el:
            continue
        try:
            rate = float(rate_el.get_text(strip=True).replace('%',''))
        except:
            continue
        if "30-year fixed" in name:
            product = "30y fixed"
        elif "15-year fixed" in name:
            product = "15y fixed"
        elif "7/6 arm" in name or "7-6 arm" in name or "7/1 arm" in name:
            product = "7/6 ARM"
        else:
            continue
        results.append({
            "source":"nerdwallet",
            "market": market,
            "product": product,
            "rate": rate,
            "apr": None,
            "headline": None,
            "link": url,
            "asof": str(date.today())
        })
    return results