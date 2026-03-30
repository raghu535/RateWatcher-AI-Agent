# RateWatcher — AI Agent for Mortgage & HELOC Alerts

Monitors multiple sources (Bankrate, Mortgage News Daily, Freddie Mac PMMS, NerdWallet, Forbes HELOC)
and alerts you when your conditions are met (e.g., CA 7/6 ARM ≤ 5.75% or drops ≥ 0.10% day-over-day).

## Quick Start
1) Create a virtualenv and install requirements:
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2) Edit `config.yaml`:
   - Set `timezone`
   - Adjust `rules` thresholds/conditions
   - Put real credentials for Slack/email alerts
3) Run once:
   ```bash
   python agent.py --once
   ```
4) Run as a daemon (poll on schedule):
   ```bash
   python agent.py
   ```

## How It Works
- `fetchers/` return normalized quotes as list of records:
  ```json
  { "source":"bankrate", "market":"CA", "product":"7/6 ARM", "rate":5.92, "apr":5.99, "headline": "optional", "asof":"2025-09-12" }
  ```
- `storage.py` stores latest snapshot and last-seen rates in SQLite `rates.db`.
- `agent.py` computes changes (day-over-day if prior exists) and applies rule predicates.
- `alerts.py` sends messages via Slack and/or Email.

## Add/Modify Sources
- Implement a new file in `fetchers/` with a `fetch(params)->list[dict]` function.
- Add it to `SITES` map in `agent.py`.

## Notes
- Respect site ToS. Prefer official APIs/RSS when provided (e.g., PMMS, MND posts).
- For dynamic pages, consider adding a headless browser (e.g., Playwright) if needed.
- This is a starter scaffold; parsers may need minor updates as site HTML changes.

### Reddit Monitoring
- Added `fetchers/reddit.py` to watch **r/Mortgages** via RSS.
- Configure in `config.yaml` under `sources` (id: `reddit_mortgages`).
- Rule `reddit_rate_watch` flags headlines mentioning "rate", "ARM", "HELOC", "California", "Bay Area", or "refi".


### Extra Reddit subs & numeric triggers
- Added sources for **r/RealEstate** and **r/personalfinance** (poll every 120 min).
- Enhanced rate parsing: extracts up to three percentages from title/summary and uses the minimum.
- New rule `reddit_low_rate_headline`: alerts when a headline includes a numeric rate ≤ 5.75%.
