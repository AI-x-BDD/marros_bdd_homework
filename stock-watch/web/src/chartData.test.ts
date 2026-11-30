import { describe, expect, it } from "vitest";
import type { UTCTimestamp } from "lightweight-charts";
import type { Bar } from "./api";
import {
  DOWN_COLOR,
  FLAT_COLOR,
  UP_COLOR,
  candleColor,
  formatLots,
  formatPrice,
  hasVolume,
  timeToDate,
  toCandles,
  toVolumes,
} from "./chartData";

const up: Bar = { date: "2026-11-27", open: 140, high: 142.5, low: 139, close: 141.5, volume_lots: 5000 };
const down: Bar = { date: "2026-11-30", open: 151, high: 151, low: 143.5, close: 149, volume_lots: 8977 };
const flat: Bar = { date: "2026-12-01", open: 149, high: 150, low: 148, close: 149, volume_lots: 10 };
const untraded: Bar = { date: "2026-12-02", open: null, high: null, low: null, close: null, volume_lots: 0 };
const index: Bar = { date: "2026-11-27", open: 39168.57, high: 39495.41, low: 38890.53, close: 39308.08, volume_lots: null };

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

describe("formatting", () => {
  it("shows prices with two decimals and thousands separators", () => {
    expect(formatPrice(39308.08)).toBe("39,308.08");
    expect(formatPrice(149)).toBe("149.00");
    expect(formatPrice(null)).toBe("–");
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
