import os
from datetime import datetime, timezone
import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ["DATABASE_URL"]

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS option_snapshot (
 id BIGSERIAL PRIMARY KEY, captured_at TIMESTAMPTZ NOT NULL, symbol TEXT NOT NULL,
 expiry TEXT NOT NULL, strike DOUBLE PRECISION, ce_oi DOUBLE PRECISION,
 ce_oi_change DOUBLE PRECISION, ce_oi_change_pct DOUBLE PRECISION, ce_volume DOUBLE PRECISION,
 ce_iv DOUBLE PRECISION, ce_ltp DOUBLE PRECISION, ce_change DOUBLE PRECISION, ce_change_pct DOUBLE PRECISION,
 ce_bid_qty DOUBLE PRECISION, ce_bid DOUBLE PRECISION, ce_ask DOUBLE PRECISION, ce_ask_qty DOUBLE PRECISION,
 ce_total_buy DOUBLE PRECISION, ce_total_sell DOUBLE PRECISION, underlying DOUBLE PRECISION,
 pe_oi DOUBLE PRECISION, pe_oi_change DOUBLE PRECISION, pe_oi_change_pct DOUBLE PRECISION, pe_volume DOUBLE PRECISION,
 pe_iv DOUBLE PRECISION, pe_ltp DOUBLE PRECISION, pe_change DOUBLE PRECISION, pe_change_pct DOUBLE PRECISION,
 pe_bid_qty DOUBLE PRECISION, pe_bid DOUBLE PRECISION, pe_ask DOUBLE PRECISION, pe_ask_qty DOUBLE PRECISION,
 pe_total_buy DOUBLE PRECISION, pe_total_sell DOUBLE PRECISION
);
CREATE INDEX IF NOT EXISTS idx_snapshot_lookup ON option_snapshot(symbol, expiry, captured_at DESC);
"""

def connect():
    return psycopg.connect(DATABASE_URL)

def init_db():
    with connect() as conn:
        conn.execute(CREATE_SQL)

def insert_snapshot(symbol, df):
    if df.empty:
        return 0
    cols = ["captured_at","symbol","expiry","strike","ce_oi","ce_oi_change","ce_oi_change_pct","ce_volume","ce_iv","ce_ltp","ce_change","ce_change_pct","ce_bid_qty","ce_bid","ce_ask","ce_ask_qty","ce_total_buy","ce_total_sell","underlying","pe_oi","pe_oi_change","pe_oi_change_pct","pe_volume","pe_iv","pe_ltp","pe_change","pe_change_pct","pe_bid_qty","pe_bid","pe_ask","pe_ask_qty","pe_total_buy","pe_total_sell"]
    sql = f"INSERT INTO option_snapshot ({','.join(cols)}) VALUES ({','.join(['%s']*len(cols))})"
    ts = datetime.now(timezone.utc)
    rows = [tuple([ts, symbol] + [r.get(c) for c in cols[2:]]) for r in df.to_dict("records")]
    with connect() as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)
    return len(rows)

def latest(symbol, limit=500):
    sql = """SELECT * FROM option_snapshot
             WHERE symbol=%s AND captured_at=(SELECT MAX(captured_at) FROM option_snapshot WHERE symbol=%s)
             ORDER BY strike LIMIT %s"""
    with connect() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, (symbol, symbol, limit))
            return cur.fetchall()
