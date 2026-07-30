import React, { useState } from "react";
import { Activity, RefreshCw, Layers, Sparkles } from "lucide-react";
import { useTickers } from "../hooks/useTickers";
import { TickerTable } from "../components/TickerTable";
import { SearchBox } from "../components/SearchBox";
import { AddTickerForm } from "../components/AddTickerForm";
import { LoadingState } from "../components/states/LoadingState";
import { EmptyState } from "../components/states/EmptyState";
import { ErrorState } from "../components/states/ErrorState";
import { getErrorMessage } from "../api/client";

interface TickerListPageProps {
  onSelectTicker?: (symbol: string) => void;
}

export const TickerListPage: React.FC<TickerListPageProps> = ({ onSelectTicker }) => {
  const [search, setSearch] = useState("");
  const { data, isLoading, isError, error, refetch, isRefetching } = useTickers({
    search: search || undefined,
  });

  const tickers = data?.results ?? [];

  return (
    <div className="min-h-screen bg-background text-foreground pb-20">
      {/* Top Glassmorphic Navigation Header */}
      <header className="glass-header py-4 px-6 mb-8">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-primary to-primary/40 flex items-center justify-center text-primary-foreground shadow-lg shadow-primary/20">
              <Activity className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-foreground flex items-center gap-2">
                <span>Yahoo Finance Scraping Dashboard</span>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-primary/10 border border-primary/20 text-primary text-[11px] font-semibold">
                  <Sparkles className="w-3 h-3" /> Live NeonDB
                </span>
              </h1>
              <p className="text-xs text-muted-foreground">
                Real-time stock quote monitoring & automated ingestion engine
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 self-end sm:self-auto">
            <button
              onClick={() => refetch()}
              disabled={isRefetching}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-card border border-border/70 hover:bg-secondary text-xs font-medium text-muted-foreground hover:text-foreground transition-all shadow-sm"
              title="Refresh Quotes"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isRefetching ? "animate-spin text-primary" : ""}`} />
              <span>{isRefetching ? "Updating..." : "Refresh"}</span>
            </button>
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-card/60 border border-border/50 text-xs text-muted-foreground">
              <span className="w-2 h-2 rounded-full bg-success animate-ping" />
              <span>Auto-polling (30s)</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Dashboard Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 space-y-8">
        {/* Top Control Bar: Add Ticker & Search */}
        <section className="p-6 rounded-2xl glass-card space-y-6">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="flex-1 max-w-xl">
              <h2 className="text-sm font-semibold text-foreground uppercase tracking-wider mb-2 flex items-center gap-2">
                <Layers className="w-4 h-4 text-primary" />
                <span>Track New Stock Ticker</span>
              </h2>
              <AddTickerForm />
            </div>

            <div className="w-full lg:w-auto flex flex-col items-start lg:items-end justify-end">
              <label className="text-xs font-medium text-muted-foreground mb-2 block">
                Filter Tracked Assets
              </label>
              <SearchBox value={search} onChange={setSearch} />
            </div>
          </div>
        </section>

        {/* Tickers Table & Status Views */}
        <section className="space-y-4">
          <div className="flex items-center justify-between px-1">
            <h3 className="text-lg font-bold tracking-tight text-foreground flex items-center gap-2">
              <span>Tracked Assets Overview</span>
              {data && (
                <span className="px-2.5 py-0.5 rounded-full bg-secondary text-secondary-foreground text-xs font-semibold">
                  {data.count} {data.count === 1 ? "ticker" : "tickers"}
                </span>
              )}
            </h3>
          </div>

          {isLoading ? (
            <LoadingState rows={5} />
          ) : isError ? (
            <ErrorState
              message={getErrorMessage(error)}
              onRetry={() => refetch()}
            />
          ) : tickers.length === 0 ? (
            <EmptyState
              title={search ? "No Matching Stocks Found" : "No Tracked Tickers Yet"}
              description={
                search
                  ? `No tickers matching "${search}" were found. Try searching for a different ticker symbol or company name.`
                  : "Use the form above to track your first stock ticker symbol (e.g., AAPL, MSFT, TSLA) and start streaming live real-time financial metrics."
              }
              onAction={search ? () => setSearch("") : undefined}
              actionLabel={search ? "Clear Search Filter" : undefined}
            />
          ) : (
            <TickerTable
              tickers={tickers}
              onSelectTicker={(sym) => {
                console.log("Selected ticker:", sym);
                if (onSelectTicker) onSelectTicker(sym);
              }}
            />
          )}
        </section>
      </main>
    </div>
  );
};
