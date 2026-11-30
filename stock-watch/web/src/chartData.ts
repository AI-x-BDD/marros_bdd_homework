import type { BusinessDay, CandlestickData, HistogramData, LineData, Time, WhitespaceData } from "lightweight-charts";
import type { Bar, IndicatorName } from "./api";

export type LineSpec = { name: IndicatorName; label: string; color: string };
export type HistogramSpec = { name: IndicatorName; label: string };
export type IndicatorPane = { title: string; lines: LineSpec[]; histogram?: HistogramSpec };

/** Drawn over the candles. */
export const MOVING_AVERAGES: LineSpec[] = [
  { name: "ma5", label: "MA5", color: "#f39c12" },
  { name: "ma10", label: "MA10", color: "#3d9be0" },
  { name: "ma20", label: "MA20", color: "#b07cd8" },
];

/** Each gets a pane of its own below the candles (and the volume, for a stock). */
export const INDICATOR_PANES: IndicatorPane[] = [
  {
    title: "乖離率",
    lines: [
      { name: "bias5", label: "BIAS5", color: "#f39c12" },
      { name: "bias10", label: "BIAS10", color: "#3d9be0" },
    ],
  },
  {
    title: "KD",
    lines: [
      { name: "k", label: "K", color: "#f39c12" },
      { name: "d", label: "D", color: "#3d9be0" },
    ],
  },
  {
    title: "MACD",
    histogram: { name: "osc", label: "OSC" },
    lines: [
      { name: "dif", label: "DIF", color: "#f39c12" },
      { name: "macd", label: "MACD", color: "#3d9be0" },
    ],
  },
];

// Taiwan quotes show a rising day in red and a falling day in green.
/** Dark theme shared by the chart and the page (styles.css repeats these as CSS variables). */
export const CHART_THEME = {
  background: "#16191d",
  text: "#d5d8dc",
  muted: "#9aa0a6",
  grid: "#24282e",
  border: "#30353c",
};

export const UP_COLOR = "#f04848";
export const DOWN_COLOR = "#22b573";
export const FLAT_COLOR = "#9e9e9e";

export function candleColor(bar: Bar): string {
  if (bar.open === null || bar.close === null || bar.close === bar.open) return FLAT_COLOR;
  return bar.close > bar.open ? UP_COLOR : DOWN_COLOR;
}

export function toCandles(bars: Bar[]): (CandlestickData<Time> | WhitespaceData<Time>)[] {
  return bars.map((bar) => {
    if (bar.open === null || bar.high === null || bar.low === null || bar.close === null) {
      return { time: bar.date };
    }
    const color = candleColor(bar);
    return {
      time: bar.date,
      open: bar.open,
      high: bar.high,
      low: bar.low,
      close: bar.close,
      color,
      borderColor: color,
      wickColor: color,
    };
  });
}

export function toVolumes(bars: Bar[]): HistogramData<Time>[] {
  return bars
    .filter((bar) => bar.volume_lots !== null)
    .map((bar) => ({ time: bar.date, value: bar.volume_lots as number, color: candleColor(bar) }));
}

export function toLine(bars: Bar[], name: IndicatorName): (LineData<Time> | WhitespaceData<Time>)[] {
  return bars.map((bar) => {
    const value = bar.indicators[name];
    return value === null ? { time: bar.date } : { time: bar.date, value };
  });
}

/** Bars above zero in red and below in green, like the candles. */
export function toHistogram(bars: Bar[], name: IndicatorName): (HistogramData<Time> | WhitespaceData<Time>)[] {
  return bars.map((bar) => {
    const value = bar.indicators[name];
    if (value === null) return { time: bar.date };
    return { time: bar.date, value, color: value >= 0 ? UP_COLOR : DOWN_COLOR };
  });
}

export function hasVolume(bars: Bar[]): boolean {
  return bars.some((bar) => bar.volume_lots !== null);
}

const priceFormat = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const lotsFormat = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
const changeFormat = new Intl.NumberFormat("en-US", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
  signDisplay: "exceptZero",
});

export function formatPrice(value: number | null): string {
  return value === null ? "–" : priceFormat.format(value);
}

export function formatLots(value: number | null): string {
  return value === null ? "–" : lotsFormat.format(value);
}

/** A rise carries a plus sign so it reads as a change, not a price. */
export function formatChange(value: number | null): string {
  return value === null ? "–" : changeFormat.format(value);
}

export function formatPercent(value: number | null): string {
  return value === null ? "–" : `${changeFormat.format(value)}%`;
}

/** Taiwan convention: red for a rise, green for a fall. */
export function changeClass(value: number | null): "up" | "down" | "flat" {
  if (value === null || value === 0) return "flat";
  return value > 0 ? "up" : "down";
}

/** The chart reports times in whichever form it parsed them; turn any of them back into YYYY-MM-DD. */
export function timeToDate(time: Time): string {
  if (typeof time === "string") return time;
  if (typeof time === "number") return new Date(time * 1000).toISOString().slice(0, 10);
  const day = time as BusinessDay;
  return `${day.year}-${String(day.month).padStart(2, "0")}-${String(day.day).padStart(2, "0")}`;
}
