import { client } from "./client";
import type {
  HistoricalPrice,
  NewsArticle,
  PaginatedResponse,
  ScrapeLog,
  Ticker,
  TickerListParams,
} from "../types";

export const tickersApi = {
  // GET /api/v1/tickers/
  list: async (params?: TickerListParams): Promise<PaginatedResponse<Ticker>> => {
    const response = await client.get<PaginatedResponse<Ticker>>("/tickers/", { params });
    return response.data;
  },

  // GET /api/v1/tickers/{symbol}/
  detail: async (symbol: string): Promise<Ticker> => {
    const response = await client.get<Ticker>(`/tickers/${symbol}/`);
    return response.data;
  },

  // POST /api/v1/tickers/ -> body: { symbol }
  create: async (symbol: string): Promise<Ticker> => {
    const response = await client.post<Ticker>("/tickers/", { symbol });
    return response.data;
  },

  // GET /api/v1/tickers/{symbol}/history/
  history: async (
    symbol: string,
    params?: { start_date?: string; end_date?: string; page?: number }
  ): Promise<PaginatedResponse<HistoricalPrice>> => {
    const response = await client.get<PaginatedResponse<HistoricalPrice>>(
      `/tickers/${symbol}/history/`,
      { params }
    );
    return response.data;
  },

  // GET /api/v1/tickers/{symbol}/news/
  news: async (symbol: string, page?: number): Promise<PaginatedResponse<NewsArticle>> => {
    const response = await client.get<PaginatedResponse<NewsArticle>>(
      `/tickers/${symbol}/news/`,
      { params: { page } }
    );
    return response.data;
  },

  // GET /api/v1/scrape-logs/
  logs: async (params?: {
    status?: string;
    ticker?: string;
    page?: number;
  }): Promise<PaginatedResponse<ScrapeLog>> => {
    const response = await client.get<PaginatedResponse<ScrapeLog>>("/scrape-logs/", {
      params,
    });
    return response.data;
  },
};
