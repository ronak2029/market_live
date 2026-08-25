# NIFTY + SENSEX LIVE

First cloud-ready data engine.

NSE/BSE -> Python worker -> PostgreSQL -> FastAPI -> dashboard.

Schedule:
- 09:15 IST start
- 15:30 IST stop
- every 30 seconds while open
- Monday-Friday in this first version

The next backend improvement is the official exchange holiday calendar.

Local:
1. Create PostgreSQL.
2. Copy .env.example to .env.
3. Set DATABASE_URL.
4. pip install -r requirements.txt
5. python worker.py

API:
uvicorn api:app --host 0.0.0.0 --port 8000

Railway:
Worker command: python worker.py
API command: uvicorn api:app --host 0.0.0.0 --port $PORT
