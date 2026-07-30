import React from "react";
import { ArrowLeft, RefreshCw, Sparkles, Building2 } from "lucide-react";
import { useTickerDetail } from "../hooks/useTickerDetail";
import { useHistory } from "../hooks/useHistory";
import { useNews } from "../hooks/useNews";
import { useScrapeLogs } from "../hooks/useScrapeLogs";
import { PriceChart } from "../components/PriceChart";
import { QuoteTable } from "../components/QuoteTable";
import { CompanyInfo } from "../components/CompanyInfo";
import { NewsList } from "../components/NewsList";
import { ScrapeLogsSection } from "../components/ScrapeLogsSection";
import { LoadingState } from "../components/states/LoadingState";
import { ErrorState } from "../components/states/ErrorState";
import { getErrorMessage } from "../api/client";
import { formatCurrency, formatChange } from "../utils/formatters";

interface TickerDetailPageProps {
  symbol: string;
  onBack: () => void;
}

export const TickerDetailPage: React.FC<TickerDetailPageProps> = ({ symbol, onBack }) => {
  const {
    data: ticker,
    isLoading: isTickerLoading,
    isError: isTickerError,
    error: tickerError,
    refetch: refetchTicker,
    isRefetching: isTickerRefetching,
  } = useTickerDetail(symbol);

  const { data: historyData, isLoading: isHistoryLoading } = useHistory(symbol);
  const { data: newsData, isLoading: isNewsLoading } = useNews(symbol);
  const { data: logsData, isLoading: isLogsLoading } = useScrapeLogs({ ticker: symbol });

  if (isTickerLoading) {
    return (
      <div className="min-h-screen bg-background text-foreground p-6 max-w-7xl mx-auto space-y-6">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-card border border-border/80 hover:bg-secondary text-sm font-medium transition-all shadow-sm"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Tickers Overview</span>
        </button>
        <LoadingState rows={6} />
      </div>
    );
  }

  if (isTickerError || !ticker) {
    return (
      <div className="min-h-screen bg-background text-foreground p-6 max-w-7xl mx-auto space-y-6">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-card border border-border/80 hover:bg-secondary text-sm font-medium transition-all shadow-sm"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Tickers Overview</span>
        </button>
        <ErrorState
          message={getErrorMessage(tickerError) || `Could not load details for ticker symbol ${symbol}.`}
          onRetry={() => refetchTicker()}
        />
      </div>
    );
  }

  const quote = ticker.latest_quote;
  const { text: changeText, isPositive, isNegative } = formatChange(quote?.change);
  const { text: pctText } = formatChange(quote?.change_percent);

  return (
    <div className="min-h-screen bg-background text-foreground pb-20 animate-in fade-in duration-200">
      {/* Sticky Glass Header */}
      <header className="glass-header py-4 px-6 mb-8">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <button
              onClick={onBack}
              className="inline-flex items-center justify-center p-2.5 rounded-xl bg-card border border-border/80 hover:bg-secondary text-muted-foreground hover:text-foreground transition-all shadow-sm active:scale-95"
              title="Back to Dashboard"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-2xl bg-primary/10 border border-primary/20 flex items-center justify-center font-bold text-primary text-lg shadow-inner">
                {ticker.symbol.slice(0, 4)}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
                    {ticker.symbol}
                  </h1>
                  {ticker.exchange && (
                    <span className="px-2 py-0.5 rounded-md bg-secondary text-muted-foreground font-semibold text-xs uppercase tracking-wider">
                      {ticker.exchange}
                    </span>
                  )}
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-primary/10 border border-primary/20 text-primary text-[10px] font-semibold">
                    <Sparkles className="w-2.5 h-2.5" /> Live
                  </span>
                </div>
                <div className="flex items-center gap-1.5 text-xs text-muted-foreground font-medium">
                  <Building2 className="w-3.5 h-3.5" />
                  <span>{ticker.company_name}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between sm:justify-end gap-6 self-stretch sm:self-auto bg-card/60 sm:bg-transparent p-3 sm:p-0 rounded-xl border border-border/40 sm:border-0">
            <div className="text-left sm:text-right">
              <div className="font-mono font-extrabold text-foreground text-2xl tracking-tight">
                {formatCurrency(quote?.current_price)}
              </div>
              <span
                className={`font-mono text-xs font-bold inline-flex items-center gap-1 px-2 py-0.5 rounded-md mt-0.5 ${
                  isPositive
                    ? "text-[#16A34A] bg-[#16A34A]/10 border border-[#16A34A]/20"
                    : isNegative
                    ? "text-[#DC2626] bg-[#DC2626]/10 border border-[#DC2626]/20"
                    : "text-muted-foreground"
                }`}
              >
                {isPositive || isNegative ? `${changeText} (${pctText}%)` : "—"}
              </span>
            </div>

            <button
              onClick={() => refetchTicker()}
              disabled={isTickerRefetching}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-card border border-border/80 hover:bg-secondary text-xs font-medium text-muted-foreground hover:text-foreground transition-all shadow-sm shrink-0"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isTickerRefetching ? "animate-spin text-primary" : ""}`} />
              <span className="hidden md:inline">{isTickerRefetching ? "Updating..." : "Refresh Quote"}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Detail Content Grid */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 space-y-8">
        {/* Price Chart Section */}
        <section>
          <PriceChart history={historyData?.results || []} isLoading={isHistoryLoading} />
        </section>

        {/* Quote Technical Grid */}
        <section>
          <QuoteTable quote={quote} />
        </section>

        {/* Company Overview & Profile */}
        <section>
          <CompanyInfo ticker={ticker} />
        </section>

        {/* News Feed & Scraper Logs in 2-column or stacked layout */}
        <section className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
          <NewsList news={newsData?.results || []} isLoading={isNewsLoading} />
          <ScrapeLogsSection logs={logsData?.results || []} isLoading={isLogsLoading} />
        </section>
      </main>
    </div>
  );
};
