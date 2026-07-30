import React from "react";
import { Building2, Globe, Users, Briefcase } from "lucide-react";
import type { Ticker } from "../types";
import { formatNumber } from "../utils/formatters";

interface CompanyInfoProps {
  ticker: Ticker | null | undefined;
}

export const CompanyInfo: React.FC<CompanyInfoProps> = ({ ticker }) => {
  if (!ticker) return null;

  return (
    <div className="w-full p-6 rounded-2xl glass-card space-y-5">
      <div className="flex items-center gap-2 border-b border-border/40 pb-3">
        <Building2 className="w-5 h-5 text-primary" />
        <h3 className="font-bold text-foreground text-base tracking-tight">
          Company Overview & Profile
        </h3>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-3.5 rounded-xl bg-background/50 border border-border/50 flex items-center gap-3">
          <Briefcase className="w-5 h-5 text-muted-foreground shrink-0" />
          <div className="truncate">
            <span className="text-xs text-muted-foreground block">Sector / Industry</span>
            <span className="text-sm font-semibold text-foreground truncate block">
              {ticker.sector || "—"} • {ticker.industry || "—"}
            </span>
          </div>
        </div>

        <div className="p-3.5 rounded-xl bg-background/50 border border-border/50 flex items-center gap-3">
          <Users className="w-5 h-5 text-muted-foreground shrink-0" />
          <div>
            <span className="text-xs text-muted-foreground block">Employees</span>
            <span className="text-sm font-semibold text-foreground font-mono">
              {ticker.full_time_employees ? formatNumber(ticker.full_time_employees) : "—"}
            </span>
          </div>
        </div>

        <div className="p-3.5 rounded-xl bg-background/50 border border-border/50 flex items-center gap-3">
          <Globe className="w-5 h-5 text-muted-foreground shrink-0" />
          <div className="truncate">
            <span className="text-xs text-muted-foreground block">Official Website</span>
            {ticker.website ? (
              <a
                href={ticker.website}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm font-semibold text-primary hover:underline truncate block"
              >
                {ticker.website.replace(/^https?:\/\/(www\.)?/, "")}
              </a>
            ) : (
              <span className="text-sm text-muted-foreground">—</span>
            )}
          </div>
        </div>
      </div>

      {ticker.business_summary && (
        <div className="pt-2">
          <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
            Business Summary
          </h4>
          <p className="text-sm text-foreground/80 leading-relaxed bg-background/30 p-4 rounded-xl border border-border/40">
            {ticker.business_summary}
          </p>
        </div>
      )}
    </div>
  );
};
