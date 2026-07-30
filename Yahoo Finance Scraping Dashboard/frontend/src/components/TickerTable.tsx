import React, { useState, useMemo } from "react";
import {
  createColumnHelper,
  flexRender,
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
} from "@tanstack/react-table";
import type { SortingState } from "@tanstack/react-table";
import { ArrowUpDown, ArrowUp, ArrowDown, TrendingUp, TrendingDown, Building2 } from "lucide-react";
import type { Ticker } from "../types";
import { formatCurrency, formatMarketCap, formatChange } from "../utils/formatters";

interface TickerTableProps {
  tickers: Ticker[];
  onSelectTicker?: (symbol: string) => void;
}

const columnHelper = createColumnHelper<Ticker>();

export const TickerTable: React.FC<TickerTableProps> = ({ tickers, onSelectTicker }) => {
  const [sorting, setSorting] = useState<SortingState>([
    { id: "symbol", desc: false },
  ]);

  const columns = useMemo(
    () => [
      columnHelper.accessor("symbol", {
        header: () => "Symbol",
        cell: (info) => {
          const symbol = info.getValue();
          const exchange = info.row.original.exchange;
          return (
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center font-bold text-primary text-xs shadow-inner">
                {symbol.slice(0, 4)}
              </div>
              <div>
                <span className="font-bold text-foreground hover:text-primary transition-colors cursor-pointer tracking-wide">
                  {symbol}
                </span>
                {exchange && (
                  <span className="block text-[10px] text-muted-foreground uppercase tracking-wider font-semibold">
                    {exchange}
                  </span>
                )}
              </div>
            </div>
          );
        },
      }),
      columnHelper.accessor("company_name", {
        header: () => "Company Name",
        cell: (info) => {
          const name = info.getValue();
          const sector = info.row.original.sector;
          return (
            <div className="max-w-[220px] truncate">
              <span className="font-medium text-foreground text-sm block truncate" title={name}>
                {name}
              </span>
              {sector && (
                <span className="text-xs text-muted-foreground truncate block">
                  {sector}
                </span>
              )}
            </div>
          );
        },
      }),
      columnHelper.accessor((row) => row.latest_quote?.current_price ?? null, {
        id: "current_price",
        header: () => "Current Price",
        cell: (info) => (
          <span className="font-mono font-semibold text-foreground text-sm">
            {formatCurrency(info.getValue())}
          </span>
        ),
      }),
      columnHelper.accessor((row) => row.latest_quote?.change ?? null, {
        id: "change",
        header: () => "Change ($)",
        cell: (info) => {
          const { text, isPositive, isNegative } = formatChange(info.getValue());
          return (
            <span
              className={`font-mono text-sm font-semibold inline-flex items-center gap-1 px-2 py-0.5 rounded-md ${
                isPositive
                  ? "text-[#16A34A] bg-[#16A34A]/10 border border-[#16A34A]/20"
                  : isNegative
                  ? "text-[#DC2626] bg-[#DC2626]/10 border border-[#DC2626]/20"
                  : "text-muted-foreground"
              }`}
            >
              {isPositive && <TrendingUp className="w-3.5 h-3.5" />}
              {isNegative && <TrendingDown className="w-3.5 h-3.5" />}
              <span>{isPositive || isNegative ? text : "—"}</span>
            </span>
          );
        },
      }),
      columnHelper.accessor((row) => row.latest_quote?.change_percent ?? null, {
        id: "change_percent",
        header: () => "Change (%)",
        cell: (info) => {
          const { text, isPositive, isNegative } = formatChange(info.getValue());
          return (
            <span
              className={`font-mono text-sm font-semibold ${
                isPositive
                  ? "text-[#16A34A]"
                  : isNegative
                  ? "text-[#DC2626]"
                  : "text-muted-foreground"
              }`}
            >
              {isPositive || isNegative ? `${text}%` : "—"}
            </span>
          );
        },
      }),
      columnHelper.accessor((row) => row.latest_quote?.market_cap ?? null, {
        id: "market_cap",
        header: () => "Market Cap",
        cell: (info) => (
          <span className="font-mono text-sm text-foreground/90 font-medium">
            {formatMarketCap(info.getValue())}
          </span>
        ),
      }),
    ],
    []
  );

  const table = useReactTable({
    data: tickers,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  return (
    <div className="w-full">
      {/* Desktop & Tablet Table View (hidden on very small screens) */}
      <div className="hidden md:block w-full overflow-x-auto rounded-2xl border border-border/70 bg-card/60 backdrop-blur-xl shadow-2xl">
        <table className="w-full border-collapse text-left">
          <thead>
            {table.getHeaderGroups().map((headerGroup) => (
              <tr key={headerGroup.id} className="border-b border-border/80 bg-background/50 text-xs text-muted-foreground uppercase tracking-wider font-semibold">
                {headerGroup.headers.map((header) => {
                  const isSorted = header.column.getIsSorted();
                  return (
                    <th
                      key={header.id}
                      onClick={header.column.getToggleSortingHandler()}
                      className="py-3.5 px-5 cursor-pointer hover:bg-secondary/40 transition-colors select-none group"
                    >
                      <div className="flex items-center gap-1.5">
                        {flexRender(header.column.columnDef.header, header.getContext())}
                        <span className="text-muted-foreground/60 group-hover:text-foreground transition-colors">
                          {isSorted === "asc" ? (
                            <ArrowUp className="w-3.5 h-3.5 text-primary" />
                          ) : isSorted === "desc" ? (
                            <ArrowDown className="w-3.5 h-3.5 text-primary" />
                          ) : (
                            <ArrowUpDown className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity" />
                          )}
                        </span>
                      </div>
                    </th>
                  );
                })}
              </tr>
            ))}
          </thead>
          <tbody className="divide-y divide-border/40 text-sm">
            {table.getRowModel().rows.map((row) => (
              <tr
                key={row.id}
                onClick={() => onSelectTicker?.(row.original.symbol)}
                className="hover:bg-secondary/50 transition-all cursor-pointer group"
              >
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id} className="py-4 px-5">
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Mobile Stacked Card List (visible on small screens) */}
      <div className="md:hidden space-y-3">
        {tickers.map((ticker) => {
          const quote = ticker.latest_quote;
          const { text: changeText, isPositive, isNegative } = formatChange(quote?.change);
          const { text: pctText } = formatChange(quote?.change_percent);

          return (
            <div
              key={ticker.symbol}
              onClick={() => onSelectTicker?.(ticker.symbol)}
              className="p-4 rounded-2xl bg-card/80 border border-border/70 shadow-lg active:scale-98 transition-all space-y-3 cursor-pointer"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center font-bold text-primary text-sm">
                    {ticker.symbol.slice(0, 4)}
                  </div>
                  <div>
                    <span className="font-bold text-foreground text-base">
                      {ticker.symbol}
                    </span>
                    <span className="text-xs text-muted-foreground block font-medium truncate max-w-[160px]">
                      {ticker.company_name}
                    </span>
                  </div>
                </div>

                <div className="text-right">
                  <div className="font-mono font-bold text-foreground text-base">
                    {formatCurrency(quote?.current_price)}
                  </div>
                  <span
                    className={`font-mono text-xs font-semibold inline-flex items-center gap-1 px-2 py-0.5 rounded-md mt-0.5 ${
                      isPositive
                        ? "text-[#16A34A] bg-[#16A34A]/10"
                        : isNegative
                        ? "text-[#DC2626] bg-[#DC2626]/10"
                        : "text-muted-foreground"
                    }`}
                  >
                    {isPositive || isNegative ? `${changeText} (${pctText}%)` : "—"}
                  </span>
                </div>
              </div>

              <div className="pt-2 border-t border-border/40 flex items-center justify-between text-xs text-muted-foreground">
                <div className="flex items-center gap-1">
                  <Building2 className="w-3.5 h-3.5" />
                  <span>{ticker.sector || "General"}</span>
                </div>
                <div>
                  <span>Mkt Cap: </span>
                  <span className="font-mono font-medium text-foreground">
                    {formatMarketCap(quote?.market_cap)}
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
