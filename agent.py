import argparse, time, yaml, pytz, datetime as dt
from apscheduler.schedulers.background import BackgroundScheduler
from pydantic import BaseModel
from typing import List, Dict, Any
from storage import DB
from alerts import SlackAlerter, EmailAlerter

# Fetcher imports
from fetchers.bankrate import fetch as fetch_bankrate
from fetchers.mnd import fetch as fetch_mnd
from fetchers.freddie_pmms import fetch as fetch_pmms
from fetchers.nerdwallet import fetch as fetch_nerd
from fetchers.forbes_heloc import fetch as fetch_forbes
from fetchers.reddit import fetch as fetch_reddit

SITES = {
    "bankrate": fetch_bankrate,
    "mortgagenewsdaily": fetch_mnd,
    "freddie_pmms": fetch_pmms,
    "nerdwallet": fetch_nerd,
    "forbes_heloc": fetch_forbes,
            "reddit": fetch_reddit,
}

class Rule(BaseModel):
    name: str
    where: str
    any_of: List[Any]
    notify: List[str]

def eval_where(rec: Dict[str, Any], where: str) -> bool:
    # VERY simple filter language; Python eval with a safe locals scope
    # Exposes: product, market, source, rate, apr, change_day, headline
    safe_locals = {**rec}
    try:
        return bool(eval(where, {}, safe_locals))
    except Exception:
        return False

def any_condition_true(rec: Dict[str, Any], conds: List[Any]) -> bool:
    for c in conds:
        if isinstance(c, dict) and "headline_contains" in c:
            terms = c["headline_contains"]
            if rec.get("headline"):
                text = rec["headline"].lower()
                if any(t.lower() in text for t in terms):
                    return True
        else:
            # treat as Python expression using rec fields
            try:
                if bool(eval(str(c), {}, rec)):
                    return True
            except Exception:
                pass
    return False

def build_alert_lines(rule: Rule, recs: List[Dict[str, Any]]) -> str:
    lines = [f"*Rule:* {rule.name}"]
    for r in recs:
        parts = [
            f"{r.get('source')} {r.get('market','')}".strip(),
            r.get('product',''),
            f"rate={r.get('rate')}%",
        ]
        if 'change_day' in r and r['change_day'] is not None:
            parts.append(f"Δ1d={r['change_day']}%")
        if r.get('headline'):
            parts.append(f"note: {r['headline']}")
        if r.get('link'):
            parts.append(f"<{r['link']}|source>")
        lines.append(" • " + " | ".join(p for p in parts if p))
    return "\n".join(lines)

def main(once=False):
    with open("config.yaml") as f:
        cfg = yaml.safe_load(f)

    tz = pytz.timezone(cfg.get("timezone", "America/Los_Angeles"))
    rules = [Rule(**r) for r in cfg["rules"]]
    alerts_cfg = cfg.get("alerts", {})
    alerters = {
        "slack": SlackAlerter(**alerts_cfg.get("slack", {})),
        "email": EmailAlerter(**alerts_cfg.get("email", {})),
    }

    db = DB("rates.db")
    scheduler = BackgroundScheduler(timezone=tz)

    def poll_source(src):
        site = src["site"]
        fetch = SITES[site]
        now = dt.datetime.now(tz)
        last = db.get_last_poll(src["id"])
        mins = src.get("frequency_minutes", 720)
        if last and (now - last).total_seconds() < mins * 60:
            return  # respect frequency
        try:
            recs = fetch(src.get("params", {}))
            # enrich with changes using prior snapshot by (source, market, product)
            for r in recs:
                prev = db.get_latest_quote(r["source"], r.get("market"), r.get("product"))
                if prev and prev.get("asof"):
                    try:
                        r["change_day"] = round(r["rate"] - prev["rate"], 3)
                    except Exception:
                        r["change_day"] = None
                else:
                    r["change_day"] = None
                db.save_quote(r)
            db.set_last_poll(src["id"], now)
            # Evaluate rules
            for rule in rules:
                hits = [r for r in recs if eval_where(r, rule.where) and any_condition_true(r, rule.any_of)]
                if hits:
                    msg = build_alert_lines(rule, hits)
                    for channel in rule.notify:
                        if channel in alerters:
                            alerters[channel].send(f"RateWatcher: {rule.name}", msg)
        except Exception as e:
            # send a one-line error to email if configured
            if "email" in alerters:
                alerters["email"].send("RateWatcher ERROR", f"{site} fetch failed: {e}")

    for src in cfg["sources"]:
        scheduler.add_job(lambda s=src: poll_source(s), 'interval', minutes=max(1, src.get("frequency_minutes", 720)))
    scheduler.start()

    if once:
        # Run immediate poll once for all sources
        for src in cfg["sources"]:
            poll_source(src)
    else:
        try:
            while True:
                time.sleep(5)
        except KeyboardInterrupt:
            scheduler.shutdown()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    main(once=args.once)