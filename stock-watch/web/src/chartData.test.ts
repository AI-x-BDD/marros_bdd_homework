import { describe, expect, it } from "vitest";
import type { UTCTimestamp } from "lightweight-charts";
import type { Bar } from "./api";
import {
  CHART_THEME,
  DOWN_COLOR,
  FLAT_COLOR,
  UP_COLOR,
  candleColor,
  changeClass,
  formatChange,
  formatLots,
  formatPercent,
  formatPrice,
  hasVolume,
  INDICATOR_PANES,
  MOVING_AVERAGES,
  timeToDate,
  toCandles,
  toHistogram,
  toLine,
  toVolumes,
} from "./chartData";
import { noIndicators } from "./testBars";

const up: Bar = { date: "2026-11-27", open: 140, high: 142.5, low: 139, close: 141.5, volume_lots: 5000, indicators: noIndicators };
const down: Bar = {
  date: "2026-11-30",
  open: 151,
  high: 151,
  low: 143.5,
  close: 149,
  volume_lots: 8977,
  indicators: { ...noIndicators, ma5: 143.9, bias5: 3.54 },
};
const flat: Bar = { date: "2026-12-01", open: 149, high: 150, low: 148, close: 149, volume_lots: 10, indicators: noIndicators };
const untraded: Bar = { date: "2026-12-02", open: null, high: null, low: null, close: null, volume_lots: 0, indicators: noIndicators };
const index: Bar = {
  date: "2026-11-27",
  open: 39168.57,
  high: 39495.41,
  low: 38890.53,
  close: 39308.08,
  volume_lots: null,
  indicators: noIndicators,
};

describe("candleColor", () => {
  it("is red when the close is above the open, as Taiwan quotes show it", () => {
    expect(candleColor(up)).toBe(UP_COLOR);
    expect(candleColor(down)).toBe(DOWN_COLOR);
    expect(candleColor(flat)).toBe(FLAT_COLOR);
  });
});

describe("toCandles", () => {
  it("colours each candle and leaves a gap for a day without board-lot trade", () => {
    expect(toCandles([up, untraded])).toEqual([
      { time: "2026-11-27", open: 140, high: 142.5, low: 139, close: 141.5, color: UP_COLOR, borderColor: UP_COLOR, wickColor: UP_COLOR },
      { time: "2026-12-02" },
    ]);
  });
});

describe("toVolumes", () => {
  it("draws every day's volume in the candle's colour, grey on a day without a candle", () => {
    expect(toVolumes([down, untraded])).toEqual([
      { time: "2026-11-30", value: 8977, color: DOWN_COLOR },
      { time: "2026-12-02", value: 0, color: FLAT_COLOR },
    ]);
  });

  it("draws nothing for an index, which has no volume", () => {
    expect(toVolumes([index])).toEqual([]);
    expect(hasVolume([index])).toBe(false);
    expect(hasVolume([index, up])).toBe(true);
  });
});

describe("toLine", () => {
  it("draws one indicator, leaving gaps where it has no value yet", () => {
    expect(toLine([up, down], "ma5")).toEqual([{ time: "2026-11-27" }, { time: "2026-11-30", value: 143.9 }]);
  });
});

describe("toHistogram", () => {
  it("draws positive bars red and negative bars green, leaving gaps where there is no value", () => {
    const withOsc = (date: string, osc: number | null): Bar => ({ ...up, date, indicators: { ...noIndicators, osc } });

    expect(toHistogram([withOsc("2026-11-25", null), withOsc("2026-11-26", 0.29), withOsc("2026-11-27", -0.5)], "osc")).toEqual([
      { time: "2026-11-25" },
      { time: "2026-11-26", value: 0.29, color: UP_COLOR },
      { time: "2026-11-27", value: -0.5, color: DOWN_COLOR },
    ]);
  });
});

describe("indicator layout", () => {
  it("puts MA5, MA10 and MA20 on the candles, then BIAS and KD in panes of their own", () => {
    expect(MOVING_AVERAGES.map((line) => line.label)).toEqual(["MA5", "MA10", "MA20"]);
    expect(INDICATOR_PANES.map((pane) => pane.lines.map((line) => line.label))).toEqual([
      ["BIAS5", "BIAS10"],
      ["K", "D"],
      ["DIF", "MACD"],
    ]);
    expect(INDICATOR_PANES.map((pane) => pane.histogram?.label)).toEqual([undefined, undefined, "OSC"]);
  });
});

describe("formatting", () => {
  it("shows prices with two decimals and thousands separators", () => {
    expect(formatPrice(39308.08)).toBe("39,308.08");
    expect(formatPrice(149)).toBe("149.00");
    expect(formatPrice(null)).toBe("–");
    expect(formatPrice(-2.41)).toBe("-2.41");
  });

  it("shows whole lots with thousands separators", () => {
    expect(formatLots(8977)).toBe("8,977");
    expect(formatLots(null)).toBe("–");
  });
});

describe("timeToDate", () => {
  it("reads the chart's time back as an ISO date in every form the library uses", () => {
    expect(timeToDate("2026-11-27")).toBe("2026-11-27");
    expect(timeToDate({ year: 2026, month: 11, day: 7 })).toBe("2026-11-07");
    expect(timeToDate((Date.UTC(2026, 10, 27) / 1000) as UTCTimestamp)).toBe("2026-11-27");
  });
});

describe("changes", () => {
  it("shows a sign on every non-zero change, and – when there is none", () => {
    expect(formatChange(7.5)).toBe("+7.50");
    expect(formatChange(-0.2)).toBe("-0.20");
    expect(formatChange(0)).toBe("0.00");
    expect(formatChange(null)).toBe("–");
  });

  it("shows the change percent with a sign and a percent sign", () => {
    expect(formatPercent(5.3)).toBe("+5.30%");
    expect(formatPercent(-0.07)).toBe("-0.07%");
    expect(formatPercent(null)).toBe("–");
  });

  it("classes a rise as up (red) and a fall as down (green)", () => {
    expect(changeClass(7.5)).toBe("up");
    expect(changeClass(-0.2)).toBe("down");
    expect(changeClass(0)).toBe("flat");
    expect(changeClass(null)).toBe("flat");
  });
});

/** WCAG relative luminance of a #rrggbb colour. */
function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = Number.parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}

describe("dark theme", () => {
  it("puts light text on a dark background", () => {
    expect(luminance(CHART_THEME.background)).toBeLessThan(0.05);
    expect(contrast(CHART_THEME.text, CHART_THEME.background)).toBeGreaterThanOrEqual(7);
    expect(contrast(CHART_THEME.muted, CHART_THEME.background)).toBeGreaterThanOrEqual(4.5);
  });

  it("keeps every candle and line colour readable, since each one is also legend text", () => {
    const colours = [
      UP_COLOR,
      DOWN_COLOR,
      FLAT_COLOR,
      ...MOVING_AVERAGES.map((line) => line.color),
      ...INDICATOR_PANES.flatMap((pane) => pane.lines.map((line) => line.color)),
    ];
    for (const colour of colours) {
      expect(contrast(colour, CHART_THEME.background), colour).toBeGreaterThanOrEqual(4.5);
    }
  });
});
