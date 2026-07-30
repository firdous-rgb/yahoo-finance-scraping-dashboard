import { useQuery } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import type { HistoricalPrice, PaginatedResponse } from "../types";

export function useHistory(
  symbol: string | null,
  params?: { start_date?: string; end_date?: string; page?: number }
) {
  return useQuery<PaginatedResponse<HistoricalPrice>>({
    queryKey: ["history", symbol, params],
    queryFn: () => {
      if (!symbol) throw new Error("Symbol is required");
      return tickersApi.history(symbol, params);
    },
    enabled: !!symbol,
    staleTime: 60000, // 1 minute stale time for historical data
  });
}
