import { useQuery } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import type { PaginatedResponse, ScrapeLog } from "../types";

export function useScrapeLogs(params?: {
  status?: string;
  ticker?: string;
  page?: number;
}) {
  return useQuery<PaginatedResponse<ScrapeLog>>({
    queryKey: ["scrape-logs", params],
    queryFn: () => tickersApi.logs(params),
    refetchInterval: 15000, // Poll scrape logs every 15s for active scraping status
    staleTime: 5000,
  });
}
