import React, { useState } from "react";
import { Terminal, CheckCircle, AlertTriangle, XCircle, Clock, ChevronDown, ChevronUp } from "lucide-react";
import type { ScrapeLog } from "../types";

interface ScrapeLogsSectionProps {
  logs: ScrapeLog[];
  isLoading?: boolean;
}

export const ScrapeLogsSection: React.FC<ScrapeLogsSectionProps> = ({ logs, isLoading }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="w-full p-6 rounded-2xl glass-card space-y-4">
      <div
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center justify-between cursor-pointer select-none group border-b border-border/40 pb-3"
      >
        <div className="flex items-center gap-2">
          <Terminal className="w-5 h-5 text-primary" />
          <h3 className="font-bold text-foreground text-base tracking-tight group-hover:text-primary transition-colors">
            Scraper Execution Logs & Audit Trail
          </h3>
          <span className="text-xs font-semibold text-muted-foreground px-2 py-0.5 rounded-full bg-secondary">
            {logs.length} {logs.length === 1 ? "run" : "runs"}
          </span>
        </div>
        <button className="p-1 rounded-lg hover:bg-secondary text-muted-foreground transition-all">
          {isExpanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </button>
      </div>

      {!isExpanded ? (
        <div onClick={() => setIsExpanded(true)} className="text-xs text-muted-foreground cursor-pointer hover:text-foreground transition-colors flex items-center justify-between">
          <span>Click to expand automated ETL ingestion audit trail for this symbol...</span>
          {logs[0] && (
            <span className="font-mono text-[11px] bg-secondary/80 px-2 py-0.5 rounded">
              Latest: {logs[0].status} ({new Date(logs[0].started_at).toLocaleTimeString()})
            </span>
          )}
        </div>
      ) : isLoading ? (
        <div className="space-y-2 py-2 animate-pulse">
          {[...Array(3)].map((_, idx) => (
            <div key={idx} className="h-12 bg-card/50 rounded-xl"></div>
          ))}
        </div>
      ) : logs.length === 0 ? (
        <div className="py-6 text-center text-muted-foreground text-sm">
          No scraper logs recorded for this symbol yet.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-border/60 bg-background/40">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-border/60 bg-background/60 text-muted-foreground uppercase font-semibold">
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4">Started At</th>
                <th className="py-2.5 px-4">Duration</th>
                <th className="py-2.5 px-4">Records Affected</th>
                <th className="py-2.5 px-4">Error / Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/30 font-mono">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-secondary/40 transition-colors">
                  <td className="py-3 px-4 font-sans font-semibold">
                    {log.status === "SUCCESS" && (
                      <span className="inline-flex items-center gap-1 text-[#16A34A] bg-[#16A34A]/10 px-2 py-0.5 rounded-md">
                        <CheckCircle className="w-3.5 h-3.5 shrink-0" />
                        <span>SUCCESS</span>
                      </span>
                    )}
                    {log.status === "PARTIAL" && (
                      <span className="inline-flex items-center gap-1 text-amber-500 bg-amber-500/10 px-2 py-0.5 rounded-md">
                        <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                        <span>PARTIAL</span>
                      </span>
                    )}
                    {log.status === "FAILED" && (
                      <span className="inline-flex items-center gap-1 text-[#DC2626] bg-[#DC2626]/10 px-2 py-0.5 rounded-md">
                        <XCircle className="w-3.5 h-3.5 shrink-0" />
                        <span>FAILED</span>
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-4 text-foreground/90">
                    <div className="flex items-center gap-1.5">
                      <Clock className="w-3 h-3 text-muted-foreground" />
                      <span>{new Date(log.started_at).toLocaleString("en-US", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit" })}</span>
                    </div>
                  </td>
                  <td className="py-3 px-4 text-foreground/90">
                    {log.duration_seconds !== null ? `${Number(log.duration_seconds).toFixed(2)}s` : "—"}
                  </td>
                  <td className="py-3 px-4 text-foreground/90 font-bold">
                    {log.records_affected}
                  </td>
                  <td className="py-3 px-4 font-sans max-w-xs truncate text-muted-foreground" title={log.error_message || ""}>
                    {log.error_message ? (
                      <span className="text-destructive font-medium">{log.error_message}</span>
                    ) : (
                      <span className="text-muted-foreground/50">None (Clean Run)</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
