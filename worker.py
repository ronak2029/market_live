import os, time, traceback
from dotenv import load_dotenv
from market_hours import market_is_open, now_ist
from nse import get_session, fetch_current_expiry as fetch_nifty
from bse import fetch_current_expiry as fetch_sensex
from db import init_db, insert_snapshot

load_dotenv()
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "30"))

def run():
    init_db()
    nse_session = None
    print("NIFTY + SENSEX LIVE WORKER STARTED")
    while True:
        try:
            if not market_is_open():
                print(f"[{now_ist():%Y-%m-%d %H:%M:%S}] Market closed. Waiting...")
                time.sleep(60)
                continue

            if nse_session is None:
                nse_session = get_session()

            print(f"[{now_ist():%H:%M:%S}] Fetching NIFTY...")
            try:
                expiry, df = fetch_nifty(nse_session)
            except Exception:
                nse_session = None
                raise
            print(f"NIFTY {expiry}: {len(df)} rows")
            print(f"Saved {insert_snapshot('NIFTY', df)} NIFTY rows.")

            print(f"[{now_ist():%H:%M:%S}] Fetching SENSEX...")
            expiry, df = fetch_sensex()
            print(f"SENSEX {expiry}: {len(df)} rows")
            print(f"Saved {insert_snapshot('SENSEX', df)} SENSEX rows.")

            time.sleep(POLL_SECONDS)
        except Exception as exc:
            print("WORKER ERROR:", exc)
            traceback.print_exc()
            time.sleep(10)

if __name__ == "__main__":
    run()
