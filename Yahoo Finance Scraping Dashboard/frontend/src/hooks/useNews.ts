import { useQuery } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import type { NewsArticle, PaginatedResponse } from "../types";

export function useNews(symbol: string | null, page: number = 1) {
  return useQuery<PaginatedResponse<NewsArticle>>({
    queryKey: ["news", symbol, page],
    queryFn: () => {
      if (!symbol) throw new Error("Symbol is required");
      return tickersApi.news(symbol, page);
    },
    enabled: !!symbol,
    refetchInterval: 120000, // Poll news every 2 mins
    staleTime: 30000,
  });
}
