import React from "react";

interface LoadingStateProps {
  rows?: number;
}

export const LoadingState: React.FC<LoadingStateProps> = ({ rows = 5 }) => {
  return (
    <div className="w-full space-y-4 animate-pulse-subtle">
      {/* Table header skeleton */}
      <div className="h-12 bg-card/80 border border-border/60 rounded-xl flex items-center px-6 gap-6 shadow-sm">
        <div className="h-4 w-20 bg-muted/60 rounded-md"></div>
        <div className="h-4 w-40 bg-muted/60 rounded-md"></div>
        <div className="h-4 w-24 bg-muted/60 rounded-md ml-auto"></div>
        <div className="h-4 w-24 bg-muted/60 rounded-md"></div>
        <div className="h-4 w-24 bg-muted/60 rounded-md"></div>
        <div className="h-4 w-28 bg-muted/60 rounded-md"></div>
      </div>

      {/* Table rows skeleton */}
      <div className="space-y-2.5">
        {Array.from({ length: rows }).map((_, index) => (
          <div
            key={index}
            className="h-16 bg-card/50 border border-border/40 rounded-xl flex items-center px-6 gap-6 transition-all"
          >
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center">
                <div className="w-5 h-5 bg-primary/20 rounded"></div>
              </div>
              <div className="h-5 w-16 bg-muted/80 rounded-md"></div>
            </div>
            <div className="h-4 w-48 bg-muted/50 rounded-md"></div>
            <div className="h-5 w-24 bg-muted/70 rounded-md ml-auto"></div>
            <div className="h-5 w-20 bg-muted/50 rounded-md"></div>
            <div className="h-6 w-16 bg-muted/60 rounded-full"></div>
            <div className="h-5 w-28 bg-muted/70 rounded-md"></div>
          </div>
        ))}
      </div>
    </div>
  );
};
