export interface Quote {
  id: number;
  ticker: number;
  current_price: string | number;
  change: string | number;
  change_percent: string | number;
  previous_close: string | number;
  open_price: string | number;
  days_low: string | number;
  days_high: string | number;
  week52_low: string | number;
  week52_high: string | number;
  volume: number;
  market_cap: number;
  pe_ratio: string | number | null;
  eps: string | number | null;
  scraped_at: string;
}

export interface Ticker {
  id: number;
  symbol: string;
  company_name: string;
  exchange: string;
  currency: string;
  sector: string;
  industry: string;
  last_scraped_at: string | null;
  latest_quote: Quote | null;
  website?: string | null;
  business_summary?: string;
  full_time_employees?: number | null;
}

export interface HistoricalPrice {
  id: number;
  ticker: number;
  date: string;
  open_price: string | number;
  high_price: string | number;
  low_price: string | number;
  close_price: string | number;
  volume: number;
}

export interface NewsArticle {
  id: number;
  ticker: number;
  title: string;
  url: string;
  source: string;
  published_at: string | null;
}

export interface ScrapeLog {
  id: number;
  ticker: number | null;
  ticker_symbol: string | null;
  status: "SUCCESS" | "PARTIAL" | "FAILED";
  started_at: string;
  finished_at: string | null;
  duration_seconds: number | null;
  records_affected: number;
  error_message: string | null;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface TickerListParams {
  search?: string;
  ordering?: string;
  page?: number;
}
