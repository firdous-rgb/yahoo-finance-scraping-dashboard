import React from "react";
import { Grid, Clock } from "lucide-react";
import type { Quote } from "../types";
import { formatCurrency, formatMarketCap, formatNumber } from "../utils/formatters";

interface QuoteTableProps {
  quote: Quote | null | undefined;
}

export const QuoteTable: React.FC<QuoteTableProps> = ({ quote }) => {
  if (!quote) {
    return (
      <div className="p-6 rounded-2xl glass-card text-center text-muted-foreground text-sm">
        No technical quote data available for this ticker yet.
      </div>
    );
  }

  const items = [
    { label: "Previous Close", value: formatCurrency(quote.previous_close) },
    { label: "Open Price", value: formatCurrency(quote.open_price) },
    {
      label: "Day's Range",
      value:
        quote.days_low && quote.days_high
          ? `${formatCurrency(quote.days_low)} - ${formatCurrency(quote.days_high)}`
          : "—",
    },
    {
      label: "52-Week Range",
      value:
        quote.week52_low && quote.week52_high
          ? `${formatCurrency(quote.week52_low)} - ${formatCurrency(quote.week52_high)}`
          : "—",
    },
    { label: "Volume", value: formatNumber(quote.volume) },
    { label: "Market Cap", value: formatMarketCap(quote.market_cap) },
    {
      label: "PE Ratio (TTM)",
      value: quote.pe_ratio !== null && quote.pe_ratio !== undefined ? Number(quote.pe_ratio).toFixed(2) : "—",
    },
    {
      label: "EPS (Diluted)",
      value: quote.eps !== null && quote.eps !== undefined ? formatCurrency(quote.eps) : "—",
    },
  ];

  return (
    <div className="w-full p-6 rounded-2xl glass-card space-y-4">
      <div className="flex items-center justify-between border-b border-border/40 pb-3">
        <div className="flex items-center gap-2">
          <Grid className="w-5 h-5 text-primary" />
          <h3 className="font-bold text-foreground text-base tracking-tight">
            Key Technical Metrics
          </h3>
        </div>
        {quote.scraped_at && (
          <span className="text-[11px] text-muted-foreground flex items-center gap-1">
            <Clock className="w-3 h-3" />
            <span>Updated: {new Date(quote.scraped_at).toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit" })}</span>
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-1">
        {items.map((item, idx) => (
          <div
            key={idx}
            className="p-3.5 rounded-xl bg-background/50 border border-border/50 flex flex-col justify-between"
          >
            <span className="text-xs font-medium text-muted-foreground mb-1">
              {item.label}
            </span>
            <span className="font-mono font-bold text-foreground text-base">
              {item.value}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
