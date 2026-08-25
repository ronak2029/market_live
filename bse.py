import requests
import pandas as pd

TIMEOUT = 15
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.bseindia.com/", "Accept": "application/json, text/plain, */*"}

def get_current_expiry():
    url = "https://api.bseindia.com/BseIndiaAPI/api/ddlExpiry_IV/w?ProductType=IO&scrip_cd=1"
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    expiries = [x["ExpiryDate"] for x in r.json().get("Table1", [])]
    if not expiries:
        raise RuntimeError("BSE returned no SENSEX expiries.")
    return expiries[0]

def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    if not s:
        return None
    try:
        f = float(s)
        return int(f) if f.is_integer() else round(f, 4)
    except (ValueError, TypeError):
        return None

def pct_change(curr, chg):
    if curr is None or chg is None:
        return None
    prev = curr - chg
    return round((chg / prev) * 100, 2) if prev > 0 else None

def fetch_current_expiry():
    expiry = get_current_expiry()
    url = f"https://api.bseindia.com/BseIndiaAPI/api/DerivOptionChain_IV/w?Expiry={expiry}&scrip_cd=1&strprice=0"
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    rows = []
    for x in r.json().get("Table", []):
        ce_oi, ce_chg, ce_ltp, ce_net = num(x.get("C_Open_Interest")), num(x.get("C_Absolute_Change_OI")), num(x.get("C_Last_Trd_Price")), num(x.get("C_NetChange"))
        pe_oi, pe_chg, pe_ltp, pe_net = num(x.get("Open_Interest")), num(x.get("Absolute_Change_OI")), num(x.get("Last_Trd_Price")), num(x.get("NetChange"))
        rows.append({
            "expiry": expiry, "strike": num(x.get("Strike_Price1") or x.get("Strike_Price")),
            "ce_oi": ce_oi, "ce_oi_change": ce_chg, "ce_oi_change_pct": pct_change(ce_oi, ce_chg),
            "ce_volume": num(x.get("C_Vol_Traded")), "ce_iv": num(x.get("C_IV")), "ce_ltp": ce_ltp,
            "ce_change": ce_net, "ce_change_pct": pct_change(ce_ltp, ce_net),
            "ce_bid_qty": num(x.get("C_BIdQty")), "ce_bid": num(x.get("C_BidPrice")), "ce_ask": num(x.get("C_OfferPrice")),
            "ce_ask_qty": num(x.get("C_OfferQty")), "ce_total_buy": None, "ce_total_sell": None,
            "underlying": num(x.get("UlaValue")),
            "pe_oi": pe_oi, "pe_oi_change": pe_chg, "pe_oi_change_pct": pct_change(pe_oi, pe_chg),
            "pe_volume": num(x.get("Vol_Traded")), "pe_iv": num(x.get("IV")), "pe_ltp": pe_ltp,
            "pe_change": pe_net, "pe_change_pct": pct_change(pe_ltp, pe_net),
            "pe_bid_qty": num(x.get("BIdQty")), "pe_bid": num(x.get("BidPrice")), "pe_ask": num(x.get("OfferPrice")),
            "pe_ask_qty": num(x.get("OfferQty")), "pe_total_buy": None, "pe_total_sell": None,
        })
    return expiry, pd.DataFrame(rows)
