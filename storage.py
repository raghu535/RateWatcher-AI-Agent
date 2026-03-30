import sqlite3, datetime as dt, json

class DB:
    def __init__(self, path):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS quotes(
            id INTEGER PRIMARY KEY,
            ts TEXT,
            source TEXT,
            market TEXT,
            product TEXT,
            rate REAL,
            apr REAL,
            headline TEXT,
            link TEXT,
            asof TEXT
        )""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS meta(
            k TEXT PRIMARY KEY,
            v TEXT
        )""")
        self.conn.commit()

    def save_quote(self, r):
        self.conn.execute(
            "INSERT INTO quotes(ts,source,market,product,rate,apr,headline,link,asof) VALUES(?,?,?,?,?,?,?,?,?)",
            (dt.datetime.utcnow().isoformat(), r.get("source"), r.get("market"), r.get("product"),
             r.get("rate"), r.get("apr"), r.get("headline"), r.get("link"), r.get("asof")))
        self.conn.commit()

    def get_latest_quote(self, source, market, product):
        cur = self.conn.execute(
            "SELECT source, market, product, rate, apr, headline, link, asof FROM quotes WHERE source=? AND market IS ? AND product IS ? ORDER BY id DESC LIMIT 1",
            (source, market, product))
        row = cur.fetchone()
        if not row: return None
        keys = ["source","market","product","rate","apr","headline","link","asof"]
        return dict(zip(keys, row))

    def get_last_poll(self, src_id):
        cur = self.conn.execute("SELECT v FROM meta WHERE k=?", (f"last_{src_id}",))
        row = cur.fetchone()
        if not row: return None
        return dt.datetime.fromisoformat(row[0])

    def set_last_poll(self, src_id, when):
        v = when.isoformat()
        self.conn.execute("INSERT INTO meta(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (f"last_{src_id}", v))
        self.conn.commit()