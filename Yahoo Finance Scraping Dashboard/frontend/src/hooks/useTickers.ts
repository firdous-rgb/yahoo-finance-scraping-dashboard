import { useQuery } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import type { TickerListParams } from "../types";

export function useTickers(params?: TickerListParams) {
  return useQuery({
    queryKey: ["tickers", params],
    queryFn: () => tickersApi.list(params),
    refetchInterval: 30000, // Background polling every 30s for live quotes
    staleTime: 10000,
  });
}
