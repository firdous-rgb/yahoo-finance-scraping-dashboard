import React, { useState } from "react";
import { Plus, Loader2, AlertCircle, CheckCircle2 } from "lucide-react";
import { useAddTicker } from "../hooks/useAddTicker";
import { getErrorMessage } from "../api/client";

export const AddTickerForm: React.FC = () => {
  const [symbol, setSymbol] = useState("");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const addTickerMutation = useAddTicker();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanSymbol = symbol.trim().toUpperCase();
    if (!cleanSymbol) return;

    setErrorMsg(null);
    setSuccessMsg(null);

    try {
      const added = await addTickerMutation.mutateAsync(cleanSymbol);
      setSuccessMsg(`Successfully tracked ${added.symbol} (${added.company_name})`);
      setSymbol("");
      // Clear success banner after 4 seconds
      setTimeout(() => setSuccessMsg(null), 4000);
    } catch (err) {
      setErrorMsg(getErrorMessage(err));
    }
  };

  return (
    <div className="w-full">
      <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
        <div className="relative flex-1">
          <input
            type="text"
            value={symbol}
            onChange={(e) => {
              setSymbol(e.target.value);
              if (errorMsg) setErrorMsg(null);
            }}
            placeholder="Enter stock ticker symbol (e.g. NVDA, TSLA, INFY.NS)..."
            disabled={addTickerMutation.isPending}
            className="w-full px-4 py-2.5 bg-card/90 border border-border/80 rounded-xl text-sm text-foreground placeholder:text-muted-foreground uppercase font-medium focus:outline-none focus:ring-2 focus:ring-primary/60 focus:border-primary disabled:opacity-50 transition-all shadow-sm"
          />
        </div>

        <button
          type="submit"
          disabled={!symbol.trim() || addTickerMutation.isPending}
          className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-primary text-primary-foreground font-medium text-sm hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-primary/20 active:scale-98"
        >
          {addTickerMutation.isPending ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Scraping Live Data...</span>
            </>
          ) : (
            <>
              <Plus className="w-4 h-4" />
              <span>Track Ticker</span>
            </>
          )}
        </button>
      </form>

      {/* Inline status feedback */}
      {errorMsg && (
        <div className="mt-3 p-3 rounded-xl bg-destructive/15 border border-destructive/30 text-destructive text-xs flex items-start gap-2.5 animate-in fade-in duration-200">
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <div className="flex-1 font-medium">{errorMsg}</div>
        </div>
      )}

      {successMsg && (
        <div className="mt-3 p-3 rounded-xl bg-success/15 border border-success/30 text-success text-xs flex items-center gap-2.5 animate-in fade-in duration-200">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <div className="flex-1 font-medium">{successMsg}</div>
        </div>
      )}
    </div>
  );
};
