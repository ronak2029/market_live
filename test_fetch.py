from nse import get_session, fetch_current_expiry as fetch_nifty
from bse import fetch_current_expiry as fetch_sensex

print("=" * 50)
print("NIFTY + SENSEX FETCH TEST")
print("=" * 50)

print("\n[NSE] Connecting...")
session = get_session()

print("[NSE] Fetching current NIFTY expiry...")
nifty_expiry, nifty = fetch_nifty(session)

print(f"NIFTY expiry : {nifty_expiry}")
print(f"NIFTY rows   : {len(nifty)}")

if not nifty.empty:
    underlying = nifty["underlying"].dropna()
    strikes = nifty["strike"].dropna()
    print(
        f"NIFTY spot  : "
        f"{underlying.iloc[0] if not underlying.empty else 'N/A'}"
    )
    print(
        f"NIFTY strikes: "
        f"{strikes.min() if not strikes.empty else 'N/A'}"
        f" -> "
        f"{strikes.max() if not strikes.empty else 'N/A'}"
    )
    print("\nFirst 3 NIFTY rows:")
    print(nifty[["expiry", "strike", "ce_oi", "ce_oi_change",
                 "ce_volume", "pe_oi", "pe_oi_change",
                 "pe_volume", "underlying"]].head(3).to_string(index=False))

print("\n[BSE] Fetching current SENSEX expiry...")
sensex_expiry, sensex = fetch_sensex()

print(f"SENSEX expiry : {sensex_expiry}")
print(f"SENSEX rows   : {len(sensex)}")

if not sensex.empty:
    underlying = sensex["underlying"].dropna()
    strikes = sensex["strike"].dropna()
    print(
        f"SENSEX spot  : "
        f"{underlying.iloc[0] if not underlying.empty else 'N/A'}"
    )
    print(
        f"SENSEX strikes: "
        f"{strikes.min() if not strikes.empty else 'N/A'}"
        f" -> "
        f"{strikes.max() if not strikes.empty else 'N/A'}"
    )
    print("\nFirst 3 SENSEX rows:")
    print(sensex[["expiry", "strike", "ce_oi", "ce_oi_change",
                  "ce_volume", "pe_oi", "pe_oi_change",
                  "pe_volume", "underlying"]].head(3).to_string(index=False))

if nifty.empty or sensex.empty:
    raise SystemExit("\nFETCH TEST FAILED: one or both datasets are empty.")

print("\n" + "=" * 50)
print("FETCH TEST PASSED")
print("=" * 50)
