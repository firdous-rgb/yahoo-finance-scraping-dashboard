import React from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({
  message = "We encountered an issue connecting to the financial data server. Please check your network connection and try again.",
  onRetry,
}) => {
  return (
    <div className="w-full py-12 px-6 rounded-2xl bg-destructive/10 border border-destructive/30 flex flex-col items-center justify-center text-center max-w-xl mx-auto my-6 shadow-xl">
      <div className="w-12 h-12 rounded-xl bg-destructive/20 flex items-center justify-center mb-4 text-destructive">
        <AlertTriangle className="w-6 h-6" />
      </div>
      <h3 className="text-lg font-semibold text-foreground mb-2">
        Unable to Load Financial Data
      </h3>
      <p className="text-muted-foreground text-sm max-w-md mb-6 leading-relaxed">
        {message}
      </p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-card border border-border/80 text-foreground font-medium hover:bg-secondary transition-all shadow-md active:scale-95"
        >
          <RefreshCw className="w-4 h-4" />
          Try Again
        </button>
      )}
    </div>
  );
};
