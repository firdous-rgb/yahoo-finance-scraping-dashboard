# 📈 Yahoo Finance Scraping Dashboard

A full-stack financial monitoring dashboard and automated data ingestion engine built with **Django REST Framework**, **NeonDB PostgreSQL**, and **React (Vite) + TypeScript + Tailwind CSS**. 

This system provides real-time stock quote tracking, historical price analytics, news gathering, and automated ingestion logging with robust error handling and fallback parsing mechanisms.

---

## 🏗️ Architecture & Technology Stack

```
+-----------------------------------------------------------------------------+
|                               FRONTEND LAYER                                |
|  React 18 + Vite + TypeScript + Tailwind CSS v3 + Recharts + TanStack Query |
+-----------------------------------------------------------------------------+
                                       |
                         HTTP / REST API (JSON payloads)
                                       v
+-----------------------------------------------------------------------------+
|                                BACKEND LAYER                                |
|   Django 4.2 + Django REST Framework + CORS Headers + Custom DRF Handlers   |
+-----------------------------------------------------------------------------+
              |                                            |
      ORM / psycopg2 / dj-database-url            HTTP / Scraping Engine
              v                                            v
+-----------------------------------+   +-------------------------------------+
|        DATABASE LAYER             |   |        DATA INGESTION LAYER         |
| NeonDB PostgreSQL (Cloud) / SQLite|   | yfinance (fast_info) + BeautifulSoup4|
+-----------------------------------+   +-------------------------------------+
```

### **Backend (`backend/`)**
* **Core:** Python 3.12, Django 4.2+, Django REST Framework (DRF)
* **Database & ORM:** PostgreSQL (NeonDB serverless cloud) via `psycopg2-binary` & `dj-database-url`, with automatic SQLite local development fallback.
* **Scraping Engine:** Modular ingestion pipeline using `yfinance` (leveraging instant JSON `fast_info` payloads), `requests` with custom User-Agent rotation, and `BeautifulSoup4` HTML parsing.
* **Resilience:** Built-in exponential backoff retries (`SCRAPE_MAX_RETRIES=3`), configurable timeout guards (`SCRAPE_TIMEOUT=10`), and detailed audit logging in `ScrapeLog`.

### **Frontend (`frontend/`)**
* **Core:** React 18, Vite 8, TypeScript, Tailwind CSS v3
* **State & Caching:** `@tanstack/react-query` (with background live quote polling every 30 seconds and automatic query invalidation).
* **Data Visualization & UI:** `recharts` for interactive historical price area charts, `@tanstack/react-table` for sortable data grids, and Lucide React icons.
* **Aesthetics:** Curated dark-mode financial dashboard aesthetics, custom gain (`#16A34A`) and loss (`#DC2626`) tokens, and glassmorphic UI components.

---

## 🚀 Setup & Installation Instructions

### 1. Repository Clone & Requirements
Ensure you have **Python 3.10+** and **Node.js 18+** installed on your machine.

```bash
git clone https://github.com/your-username/yahoo-finance-scraping-dashboard.git
cd "Yahoo Finance Scraping Dashboard"
```

---

### 2. Backend Setup (`backend/`)

1. **Navigate to backend and create a virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your **NeonDB PostgreSQL connection string** (or leave `DATABASE_URL` empty to fallback to local SQLite):
   ```env
   DEBUG=True
   SECRET_KEY=django-insecure-dev-key
   ALLOWED_HOSTS=localhost,127.0.0.1
   SCRAPE_REQUEST_DELAY=1
   SCRAPE_MAX_RETRIES=3
   SCRAPE_TIMEOUT=10
   DATABASE_URL="postgresql://<USER>:<PASSWORD>@<NEON_HOST>/<DB_NAME>?sslmode=require"
   ```

4. **Run database migrations:**
   ```bash
   python manage.py migrate --settings=config.settings
   ```

5. **Seed initial stock tickers (`AAPL`, `MSFT`, `TSLA`, `INFY.NS`):**
   ```bash
   python manage.py seed_tickers --settings=config.settings
   ```
   *Note: To manually run an immediate scrape for all tracked tickers from the terminal:*
   ```bash
   python manage.py scrape --all --settings=config.settings
   ```

6. **Start the Django REST API development server:**
   ```bash
   python manage.py runserver 8000 --settings=config.settings
   ```
   The backend API will now be live at `http://127.0.0.1:8000/api/v1/`.

---

### 3. Frontend Setup (`frontend/`)

1. **Open a new terminal window and navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install Node dependencies:**
   ```bash
   npm install
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Ensure it points to your locally running backend API:
   ```env
   VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
   ```

4. **Start the Vite development server:**
   ```bash
   npm run dev
   ```
   Open your browser and navigate to `http://localhost:5173/` to view the dashboard!

---

## 🗄️ Database Strategy: Local vs. Production

### **SQLite Fallback (Local Development)**
When `DATABASE_URL` is omitted or empty in `.env`, the application automatically defaults to a file-based SQLite database (`backend/db.sqlite3`). This provides zero-config local development without needing cloud database credentials or Docker containers.

### **NeonDB PostgreSQL (Serverless Cloud & Ephemeral Disks)**
In cloud hosting environments (like Render, Heroku, or AWS ECS), application container file systems are **ephemeral** — meaning any modifications to local files (such as a local SQLite DB) are wiped clean whenever containers restart or scale. 

To ensure persistent data storage in production, the app integrates with **NeonDB PostgreSQL** via `dj-database-url`. By providing a standard PostgreSQL connection string with `sslmode=require`, all Tickers, historical price candles, news articles, and ETL audit logs are securely stored in a scalable cloud database.

---

## 🔍 Data Collection Approach & Libraries Used

The scraping engine (`backend/apps/scraper/`) uses a multi-layered fallback strategy to guarantee data availability without blocking API requests:
1. **Primary Price & Quote Ingestion (`yfinance.fast_info`)**: Standard `yf.Ticker.info` calls can be slow (>60s) due to background metadata aggregation. Our engine prioritizes `fast_info`, which fetches lightweight, instant JSON payloads directly from Yahoo Finance API endpoints for all critical price, volume, and market cap metrics.
2. **Metadata & Company Profile (`yfinance` / `requests`)**: Company summary text, sector, industry, website, and employee counts are extracted via secondary metadata calls, gracefully defaulting to `None` if unavailable.
3. **News & Historical Prices (`yfinance` + `BeautifulSoup4`)**: Historical candlestick data (Open, High, Low, Close, Volume) and publisher headlines are parsed and stored in relational tables using upsert logic (`update_or_create`) to prevent duplicates.
4. **Resilience & Audit Logging**: The HTTP client (`clients.py`) wraps requests in exponential backoff retry loops. Every scraping attempt generates an immutable `ScrapeLog` record recording start/finish timestamps, total records affected, and human-readable error messages.

---

## 📡 API Documentation & Endpoints

All endpoints are mounted under `http://127.0.0.1:8000/api/v1/` and return JSON payloads.

| Method | Endpoint | Description | Query Parameters |
|---|---|---|---|
| `GET` | `/tickers/` | List all tracked tickers and their latest live quote. | `?search=apple` (filter by symbol/name)<br>`?ordering=-symbol`<br>`?page=1` |
| `POST` | `/tickers/` | Track a new stock symbol. Triggers immediate live scrape. | Request Body: `{"symbol": "NVDA"}` |
| `GET` | `/tickers/{symbol}/` | Get full company details, website, summary, and quote. | — |
| `GET` | `/tickers/{symbol}/history/` | Get historical daily candlestick price data. | `?start_date=2026-01-01`<br>`?end_date=2026-07-26`<br>`?page=1` |
| `GET` | `/tickers/{symbol}/news/` | Get recent news articles and press releases. | `?page=1` |
| `GET` | `/scrape-logs/` | List ETL scraper execution logs and audit trail. | `?status=SUCCESS`<br>`?ticker=AAPL`<br>`?page=1` |

### **Example Request & Response (`POST /api/v1/tickers/`)**
**Request:**
```http
POST /api/v1/tickers/ HTTP/1.1
Content-Type: application/json

{
  "symbol": "NVDA"
}
```

**Response (`200 OK` or `201 Created`):**
```json
{
  "id": 5,
  "symbol": "NVDA",
  "company_name": "NVIDIA Corporation",
  "exchange": "NMS",
  "currency": "USD",
  "sector": "Technology",
  "industry": "Semiconductors",
  "last_scraped_at": "2026-07-26T14:25:00.123456Z",
  "website": "https://www.nvidia.com",
  "business_summary": "NVIDIA Corporation provides graphics and compute and networking solutions in the United States, Taiwan, China, and internationally...",
  "full_time_employees": 29600,
  "latest_quote": {
    "id": 12,
    "ticker": 5,
    "current_price": "118.2500",
    "change": "+3.4500",
    "change_percent": "+3.0000",
    "previous_close": "114.8000",
    "open_price": "115.5000",
    "days_low": "115.0000",
    "days_high": "119.0000",
    "week52_low": "39.2300",
    "week52_high": "140.7600",
    "volume": 65123400,
    "market_cap": 2900000000000,
    "pe_ratio": "68.5000",
    "eps": "1.7200",
    "scraped_at": "2026-07-26T14:25:00.123456Z"
  }
}
```

---

## ☁️ Deployment Instructions

### **1. Backend Deployment on Render (with NeonDB)**
1. In your Render Dashboard, click **New > Blueprint** and connect your GitHub repository.
2. Render will automatically detect `backend/render.yaml` and set up the `yahoo-finance-dashboard-backend` web service using Gunicorn and `./build.sh`.
3. In the Render environment variables tab, add your NeonDB connection string:
   ```env
   DATABASE_URL=postgresql://user:password@ep-something.us-east-2.aws.neon.tech/dbname?sslmode=require
   ```
4. Click **Deploy**. The script will automatically install requirements, collect static files, run PostgreSQL migrations, and seed initial tickers!

### **2. Frontend Deployment on Vercel**
1. In your Vercel Dashboard, click **Add New > Project** and import your GitHub repository.
2. Set the **Root Directory** to `frontend`.
3. Set the **Framework Preset** to **Vite**.
4. Add the environment variable pointing to your deployed Render backend API URL:
   ```env
   VITE_API_BASE_URL=https://yahoo-finance-dashboard-backend.onrender.com/api/v1
   ```
5. Click **Deploy**. Vercel will build the React TypeScript app and use `vercel.json` to handle SPA routing fallbacks!

---

## ⚠️ Known Limitations & Future Improvements

* **Yahoo Finance Rate Limiting:** Yahoo Finance endpoints enforce IP-based rate limiting on high-frequency scraping. If making >100 requests per minute from a single server IP, requests may temporarily return HTTP 429. *Future Improvement: Integrate proxy rotation or official financial websocket streams (e.g., Polygon.io / Alpaca).*
* **Cold Starts on NeonDB / Render:** Serverless cloud endpoints may take 2-3 seconds to spin up after periods of inactivity. *Future Improvement: Implement Redis caching layer or scheduled cron pingers.*
* **Real-time WebSockets:** Currently, the frontend uses React Query background polling (every 30s) to stream live prices. *Future Improvement: Implement Django Channels and WebSocket connections for instant tick-by-tick streaming.*
