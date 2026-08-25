from fastapi import FastAPI
from db import latest

app = FastAPI(title="NIFTY + SENSEX LIVE")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/latest/{symbol}")
def latest_data(symbol: str):
    symbol = symbol.upper()
    if symbol not in {"NIFTY", "SENSEX"}:
        return {"error": "symbol must be NIFTY or SENSEX"}
    return {"symbol": symbol, "rows": latest(symbol)}
