import React, { useState, useMemo } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { TrendingUp } from "lucide-react";
import type { HistoricalPrice } from "../types";
import { formatCurrency } from "../utils/formatters";

interface PriceChartProps {
  history: HistoricalPrice[];
  isLoading?: boolean;
}

type RangeOption = "1M" | "3M" | "6M" | "1Y" | "ALL";

export const PriceChart: React.FC<PriceChartProps> = ({ history, isLoading }) => {
  const [range, setRange] = useState<RangeOption>("ALL");

  // Sort history chronologically (ascending by date) for charting
  const sortedData = useMemo(() => {
    if (!history || history.length === 0) return [];
    const copy = [...history].sort(
      (a, b) => new Date(a.date).getTime() - new Date(b.date).getTime()
    );

    if (range === "ALL") return copy;

    const now = new Date();
    let monthsToSubtract = 1;
    if (range === "3M") monthsToSubtract = 3;
    if (range === "6M") monthsToSubtract = 6;
    if (range === "1Y") monthsToSubtract = 12;

    const cutoff = new Date();
    cutoff.setMonth(now.getMonth() - monthsToSubtract);

    return copy.filter((item) => new Date(item.date) >= cutoff);
  }, [history, range]);

  const ranges: RangeOption[] = ["1M", "3M", "6M", "1Y", "ALL"];

  // Determine if overall trend in period is positive
  const isPositiveTrend = useMemo(() => {
    if (sortedData.length < 2) return true;
    const first = Number(sortedData[0].close_price);
    const last = Number(sortedData[sortedData.length - 1].close_price);
    return last >= first;
  }, [sortedData]);

  const strokeColor = isPositiveTrend ? "#16A34A" : "#DC2626";
  const gradientId = isPositiveTrend ? "colorPositive" : "colorNegative";

  return (
    <div className="w-full p-6 rounded-2xl glass-card space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-border/40 pb-4">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-5 h-5 text-primary" />
          <h3 className="font-bold text-foreground text-base tracking-tight">
            Historical Price Performance
          </h3>
          <span className="text-xs text-muted-foreground ml-2">
            ({sortedData.length} data points)
          </span>
        </div>

        {/* Range Selectors */}
        <div className="flex items-center gap-1 bg-background/80 p-1 rounded-xl border border-border/60 self-start sm:self-auto">
          {ranges.map((r) => (
            <button
              key={r}
              onClick={() => setRange(r)}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                range === r
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground hover:bg-secondary/60"
              }`}
            >
              {r}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div className="h-[320px] w-full bg-card/40 rounded-xl animate-pulse flex items-center justify-center">
          <span className="text-sm text-muted-foreground font-medium">
            Loading interactive price chart...
          </span>
        </div>
      ) : sortedData.length === 0 ? (
        <div className="h-[320px] w-full rounded-xl border border-dashed border-border/60 flex flex-col items-center justify-center text-center p-6">
          <p className="text-sm text-muted-foreground font-medium">
            No historical price data available for the selected timeframe ({range}).
          </p>
          {range !== "ALL" && (
            <button
              onClick={() => setRange("ALL")}
              className="mt-3 text-xs text-primary underline hover:text-primary/80"
            >
              View ALL historical data
            </button>
          )}
        </div>
      ) : (
        <div className="w-full h-[320px] pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart
              data={sortedData}
              margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
            >
              <defs>
                <linearGradient id="colorPositive" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#16A34A" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#16A34A" stopOpacity={0.0} />
                </linearGradient>
                <linearGradient id="colorNegative" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#DC2626" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#DC2626" stopOpacity={0.0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.3} />
              <XAxis
                dataKey="date"
                stroke="hsl(var(--muted-foreground))"
                fontSize={11}
                tickLine={false}
                axisLine={false}
                tickFormatter={(val) => {
                  if (!val) return "";
                  const d = new Date(val);
                  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
                }}
              />
              <YAxis
                stroke="hsl(var(--muted-foreground))"
                fontSize={11}
                tickLine={false}
                axisLine={false}
                domain={["auto", "auto"]}
                tickFormatter={(val) => `$${Number(val).toFixed(0)}`}
              />
              <Tooltip
                content={({ active, payload, label }) => {
                  if (active && payload && payload.length) {
                    const data = payload[0].payload as HistoricalPrice;
                    return (
                      <div className="bg-card/95 backdrop-blur-md border border-border p-3 rounded-xl shadow-xl text-xs space-y-1.5">
                        <div className="font-semibold text-muted-foreground border-b border-border/40 pb-1">
                          {label ? new Date(label).toLocaleDateString("en-US", { weekday: "short", year: "numeric", month: "short", day: "numeric" }) : ""}
                        </div>
                        <div className="flex items-center justify-between gap-4">
                          <span className="text-muted-foreground">Close Price:</span>
                          <span className="font-mono font-bold text-foreground text-sm">
                            {formatCurrency(data.close_price)}
                          </span>
                        </div>
                        <div className="flex items-center justify-between gap-4 text-[11px] text-muted-foreground">
                          <span>Open: {formatCurrency(data.open_price)}</span>
                          <span>Vol: {Number(data.volume || 0).toLocaleString()}</span>
                        </div>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Area
                type="monotone"
                dataKey="close_price"
                stroke={strokeColor}
                strokeWidth={2.5}
                fillOpacity={1}
                fill={`url(#${gradientId})`}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
};
