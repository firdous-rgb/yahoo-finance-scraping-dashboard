import React from "react";
import { TrendingUp, PlusCircle } from "lucide-react";

interface EmptyStateProps {
  title?: string;
  description?: string;
  onAction?: () => void;
  actionLabel?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title = "No Tracked Tickers Found",
  description = "Get started by tracking your first stock ticker symbol to view live quotes and historical analytics.",
  onAction,
  actionLabel = "Add Stock Ticker",
}) => {
  return (
    <div className="w-full py-16 px-6 glass-card rounded-2xl flex flex-col items-center justify-center text-center max-w-2xl mx-auto my-8 border-dashed border-border/80">
      <div className="w-16 h-16 rounded-2xl bg-primary/10 border border-primary/20 flex items-center justify-center mb-6 text-primary shadow-lg shadow-primary/5">
        <TrendingUp className="w-8 h-8" />
      </div>
      <h3 className="text-2xl font-semibold tracking-tight text-foreground mb-2">
        {title}
      </h3>
      <p className="text-muted-foreground text-sm max-w-md mb-8 leading-relaxed">
        {description}
      </p>
      {onAction && (
        <button
          onClick={onAction}
          className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-primary text-primary-foreground font-medium hover:bg-primary/90 transition-all shadow-lg shadow-primary/25 hover:shadow-primary/40 active:scale-98"
        >
          <PlusCircle className="w-5 h-5" />
          {actionLabel}
        </button>
      )}
    </div>
  );
};
