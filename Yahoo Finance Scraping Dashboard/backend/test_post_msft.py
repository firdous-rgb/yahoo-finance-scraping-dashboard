"""Test POST /api/v1/tickers/ with a real symbol (triggers live scrape)."""
import json
import requests

BASE = "http://127.0.0.1:8000/api/v1"

print("POST /api/v1/tickers/ with MSFT (re-scrape existing ticker -> 200)")
print("Sending request (may take 30-60s while scraper runs)...")

r = requests.post(f"{BASE}/tickers/", json={"symbol": "MSFT"}, timeout=180)

print(f"\nStatus: {r.status_code}  (expected 200 since MSFT already exists)")
d = r.json()
print(f"Symbol       : {d.get('symbol')}")
print(f"Company      : {d.get('company_name')}")
print(f"Sector       : {d.get('sector')}")
print(f"Website      : {d.get('website')}")

lq = d.get("latest_quote") or {}
print(f"Price        : {lq.get('current_price')}")
print(f"Market Cap   : {lq.get('market_cap')}")
print(f"52w Low/High : {lq.get('week52_low')} / {lq.get('week52_high')}")
print(f"PE Ratio     : {lq.get('pe_ratio')}")
print(f"EPS          : {lq.get('eps')}")
print(f"Scraped at   : {lq.get('scraped_at')}")
