import { useQuery } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import type { Ticker } from "../types";

export function useTickerDetail(symbol: string | null) {
  return useQuery<Ticker>({
    queryKey: ["ticker", symbol],
    queryFn: () => {
      if (!symbol) throw new Error("Symbol is required");
      return tickersApi.detail(symbol);
    },
    enabled: !!symbol,
    refetchInterval: 30000, // Live poll every 30s
    staleTime: 10000,
  });
}
