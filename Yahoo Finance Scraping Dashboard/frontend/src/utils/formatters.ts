export function formatCurrency(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "—";

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatMarketCap(value: number | string | null | undefined): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num) || num === 0) return "—";

  if (num >= 1e12) {
    return `$${(num / 1e12).toFixed(2)}T`;
  }
  if (num >= 1e9) {
    return `$${(num / 1e9).toFixed(2)}B`;
  }
  if (num >= 1e6) {
    return `$${(num / 1e6).toFixed(2)}M`;
  }
  if (num >= 1e3) {
    return `$${(num / 1e3).toFixed(2)}K`;
  }
  return `$${num.toLocaleString()}`;
}

export function formatNumber(value: number | string | null | undefined): string {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "—";
  return num.toLocaleString();
}

export function formatChange(value: string | number | null | undefined): {
  text: string;
  isPositive: boolean;
  isNegative: boolean;
} {
  if (value === null || value === undefined || value === "") {
    return { text: "0.00", isPositive: false, isNegative: false };
  }
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num) || num === 0) {
    return { text: "0.00", isPositive: false, isNegative: false };
  }

  const isPositive = num > 0;
  const isNegative = num < 0;
  const prefix = isPositive ? "+" : "";
  return {
    text: `${prefix}${num.toFixed(2)}`,
    isPositive,
    isNegative,
  };
}
