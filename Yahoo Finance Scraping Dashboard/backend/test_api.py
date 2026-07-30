"""
Quick end-to-end API test against the local dev server.
Run: python test_api.py
"""
import json
import time

import requests

BASE = "http://127.0.0.1:8000/api/v1"
SEP = "-" * 65
PASS = "[PASS]"
FAIL = "[FAIL]"


def check(label, response, expected_status, check_fn=None):
    ok = response.status_code == expected_status
    if check_fn:
        try:
            ok = ok and check_fn(response.json())
        except Exception:
            ok = False

    icon = PASS if ok else FAIL
    print(f"{icon}  [{response.status_code}]  {label}")

    if not ok:
        print(f"      Expected status: {expected_status}")
        try:
            print(f"      Body: {json.dumps(response.json(), default=str)[:300]}")
        except Exception:
            print(f"      Body: {response.text[:200]}")
    return ok


def pretty(data, limit=600):
    return json.dumps(data, indent=2, default=str)[:limit]


print(SEP)
print("  Yahoo Finance Dashboard — API Endpoint Tests")
print(SEP)

results = []

# ----------------------------------------------------------------
# 1. GET /api/v1/tickers/
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/tickers/", timeout=20)
data = r.json()
ok = check(
    "GET /api/v1/tickers/",
    r, 200,
    lambda d: "count" in d and "results" in d and len(d["results"]) > 0,
)
results.append(ok)
if ok:
    first = data["results"][0]
    print(f"      count={data['count']} | first ticker={first.get('symbol')} | latest_quote={'yes' if first.get('latest_quote') else 'null'}")

# ----------------------------------------------------------------
# 2. GET /api/v1/tickers/?search=apple
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/tickers/?search=apple", timeout=20)
ok = check("GET /api/v1/tickers/?search=apple", r, 200,
           lambda d: "results" in d)
results.append(ok)
if ok:
    print(f"      search results count: {r.json()['count']}")

# ----------------------------------------------------------------
# 3. GET /api/v1/tickers/AAPL/
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/tickers/AAPL/", timeout=20)
ok = check("GET /api/v1/tickers/AAPL/", r, 200,
           lambda d: d.get("symbol") == "AAPL" and "latest_quote" in d)
results.append(ok)
if ok:
    d = r.json()
    lq = d.get("latest_quote") or {}
    print(f"      company={d.get('company_name')} | sector={d.get('sector')}")
    print(f"      latest_quote price={lq.get('current_price')} | mktcap={lq.get('market_cap')}")

# ----------------------------------------------------------------
# 4. GET /api/v1/tickers/AAPL/history/?start_date=2026-06-01
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/tickers/AAPL/history/?start_date=2026-06-01", timeout=20)
ok = check("GET /api/v1/tickers/AAPL/history/ (date filtered)", r, 200,
           lambda d: "results" in d)
results.append(ok)
if ok:
    d = r.json()
    print(f"      candles in range: {d['count']}")
    if d["results"]:
        c = d["results"][0]
        print(f"      latest candle: date={c['date']} close={c['close_price']}")

# ----------------------------------------------------------------
# 5. GET /api/v1/tickers/AAPL/news/
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/tickers/AAPL/news/", timeout=20)
ok = check("GET /api/v1/tickers/AAPL/news/", r, 200,
           lambda d: "results" in d)
results.append(ok)
if ok:
    d = r.json()
    print(f"      articles: {d['count']}")
    if d["results"]:
        print(f"      latest: {d['results'][0]['title'][:55]}...")

# ----------------------------------------------------------------
# 6. GET /api/v1/scrape-logs/?status=SUCCESS&ticker=AAPL
# ----------------------------------------------------------------
r = requests.get(f"{BASE}/scrape-logs/?status=SUCCESS&ticker=AAPL", timeout=20)
ok = check("GET /api/v1/scrape-logs/?status=SUCCESS&ticker=AAPL", r, 200,
           lambda d: "results" in d)
results.append(ok)
if ok:
    d = r.json()
    print(f"      SUCCESS logs for AAPL: {d['count']}")
    if d["results"]:
        lg = d["results"][0]
        print(f"      latest: status={lg['status']} | records={lg['records_affected']} | duration={lg['duration_seconds']}s")

# ----------------------------------------------------------------
# 7. POST /api/v1/tickers/ — missing symbol → 400
# ----------------------------------------------------------------
r = requests.post(f"{BASE}/tickers/", json={}, timeout=10)
ok = check("POST /api/v1/tickers/ (missing symbol -> 400)", r, 400,
           lambda d: "detail" in d)
results.append(ok)
if ok:
    print(f"      detail: {r.json()['detail']}")

# ----------------------------------------------------------------
# 8. POST /api/v1/tickers/ — invalid symbol → 422
# ----------------------------------------------------------------
print(f"\n  [Note] Testing invalid ticker (yfinance call takes ~5s)...")
r = requests.post(f"{BASE}/tickers/", json={"symbol": "INVALID123XYZ"}, timeout=60)
ok = check("POST /api/v1/tickers/ (invalid symbol -> 422)", r, 422,
           lambda d: "detail" in d and "traceback" not in str(d).lower())
results.append(ok)
if ok:
    print(f"      detail: {r.json()['detail'][:100]}")

# ----------------------------------------------------------------
# Summary
# ----------------------------------------------------------------
print(SEP)
passed = sum(results)
total = len(results)
print(f"  Results: {passed}/{total} tests passed")
if passed == total:
    print("  ALL TESTS PASSED")
else:
    print("  SOME TESTS FAILED — see details above")
print(SEP)
