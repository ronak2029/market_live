import requests
import pandas as pd

TIMEOUT = 15
BASE_HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "accept-language": "en-US,en;q=0.9,en-IN;q=0.8",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/151.0.0.0 Safari/537.36",
}

def get_session():
    s = requests.Session()
    s.headers.update(BASE_HEADERS)
    s.get("https://www.nseindia.com/option-chain", timeout=TIMEOUT)
    return s

def get_current_expiry(session):
    url = "https://www.nseindia.com/api/option-chain-contract-info?symbol=NIFTY"
    h = {"accept": "application/json, text/plain, */*", "referer": "https://www.nseindia.com/option-chain"}
    r = session.get(url, headers=h, timeout=TIMEOUT)
    if r.status_code in (401, 403):
        session.cookies.clear()
        session.get("https://www.nseindia.com/option-chain", timeout=TIMEOUT)
        r = session.get(url, headers=h, timeout=TIMEOUT)
    r.raise_for_status()
    expiries = r.json().get("expiryDates", [])
    if not expiries:
        raise RuntimeError("NSE returned no NIFTY expiries.")
    return expiries[0]

def fetch_current_expiry(session):
    expiry = get_current_expiry(session)
    url = f"https://www.nseindia.com/api/option-chain-v3?type=Indices&symbol=NIFTY&expiry={expiry}"
    h = {"accept": "application/json, text/plain, */*", "referer": "https://www.nseindia.com/option-chain"}
    r = session.get(url, headers=h, timeout=TIMEOUT)
    if r.status_code in (401, 403):
        session.cookies.clear()
        session.get("https://www.nseindia.com/option-chain", timeout=TIMEOUT)
        r = session.get(url, headers=h, timeout=TIMEOUT)
    r.raise_for_status()
    raw = r.json().get("filtered", {}).get("data", [])
    rows = []
    for item in raw:
        ce, pe = item.get("CE") or {}, item.get("PE") or {}
        rows.append({
            "expiry": expiry, "strike": item.get("strikePrice"),
            "ce_oi": ce.get("openInterest"), "ce_oi_change": ce.get("changeinOpenInterest"),
            "ce_oi_change_pct": ce.get("pchangeinOpenInterest"), "ce_volume": ce.get("totalTradedVolume"),
            "ce_iv": ce.get("impliedVolatility"), "ce_ltp": ce.get("lastPrice"), "ce_change": ce.get("change"),
            "ce_change_pct": ce.get("pChange"), "ce_bid_qty": ce.get("buyQuantity1"), "ce_bid": ce.get("buyPrice1"),
            "ce_ask": ce.get("sellPrice1"), "ce_ask_qty": ce.get("sellQuantity1"),
            "ce_total_buy": ce.get("totalBuyQuantity"), "ce_total_sell": ce.get("totalSellQuantity"),
            "underlying": ce.get("underlyingValue"),
            "pe_oi": pe.get("openInterest"), "pe_oi_change": pe.get("changeinOpenInterest"),
            "pe_oi_change_pct": pe.get("pchangeinOpenInterest"), "pe_volume": pe.get("totalTradedVolume"),
            "pe_iv": pe.get("impliedVolatility"), "pe_ltp": pe.get("lastPrice"), "pe_change": pe.get("change"),
            "pe_change_pct": pe.get("pChange"), "pe_bid_qty": pe.get("buyQuantity1"), "pe_bid": pe.get("buyPrice1"),
            "pe_ask": pe.get("sellPrice1"), "pe_ask_qty": pe.get("sellQuantity1"),
            "pe_total_buy": pe.get("totalBuyQuantity"), "pe_total_sell": pe.get("totalSellQuantity"),
        })
    return expiry, pd.DataFrame(rows)
