import { useMutation, useQueryClient } from "@tanstack/react-query";
import { tickersApi } from "../api/tickers";
import { getErrorMessage } from "../api/client";

export function useAddTicker() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (symbol: string) => {
      return await tickersApi.create(symbol);
    },
    onSuccess: () => {
      // Invalidate tickers list so the table updates with the newly scraped ticker
      queryClient.invalidateQueries({ queryKey: ["tickers"] });
    },
    onError: (error) => {
      console.error("Failed to add ticker:", getErrorMessage(error));
    },
  });
}
