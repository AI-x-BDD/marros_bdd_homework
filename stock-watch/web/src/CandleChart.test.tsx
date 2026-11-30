import { cleanup, render } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const library = vi.hoisted(() => {
  const series: { definition: string; data: unknown[]; pane: number | undefined }[] = [];
  const chart = {
    addSeries: vi.fn((definition: string, _options: unknown, pane?: number) => {
      const entry = { definition, data: [] as unknown[], pane };
      series.push(entry);
      return { setData: (data: unknown[]) => (entry.data = data) };
    }),
    subscribeCrosshairMove: vi.fn(),
    panes: () => [{ setStretchFactor: vi.fn() }],
    timeScale: () => ({ fitContent: vi.fn() }),
    remove: vi.fn(),
  };
  return { series, chart, createChart: vi.fn((_container: HTMLElement, _options: unknown) => chart) };
});

vi.mock("lightweight-charts", () => ({
  createChart: library.createChart,
  CandlestickSeries: "Candlestick",
  HistogramSeries: "Histogram",
  LineSeries: "Line",
}));

import type { DailyChart } from "./api";
import { CandleChart } from "./CandleChart";
import { CHART_THEME } from "./chartData";
import { noIndicators } from "./testBars";

const stock: DailyChart = {
  code: "5483",
  name: "中美晶",
  bars: [
    {
      date: "2026-11-30",
      open: 145.5,
      high: 151,
      low: 143.5,
      close: 149,
      volume_lots: 8977,
      indicators: { ...noIndicators, ma5: 143.9, bias5: 3.54, k: 58.33, osc: -0.5 },
    },
  ],
};
const index: DailyChart = {
  code: "TAIEX",
  name: "加權指數",
  bars: [
    {
      date: "2026-11-27",
      open: 39168.57,
      high: 39495.41,
      low: 38890.53,
      close: 39308.08,
      volume_lots: null,
      indicators: noIndicators,
    },
  ],
};

beforeEach(() => {
  library.series.length = 0;
  vi.clearAllMocks();
});
afterEach(cleanup);

describe("CandleChart", () => {
  it("draws candles with moving averages, then volume, BIAS, KD and MACD panes below them", () => {
    render(<CandleChart chart={stock} />);

    expect(library.series.map((s) => [s.definition, s.pane])).toEqual([
      ["Candlestick", undefined],
      ["Line", undefined],
      ["Line", undefined],
      ["Line", undefined],
      ["Histogram", 1],
      ["Line", 2],
      ["Line", 2],
      ["Line", 3],
      ["Line", 3],
      ["Histogram", 4],
      ["Line", 4],
      ["Line", 4],
    ]);
    expect(library.series[0].data).toHaveLength(1);
    expect(library.series[1].data).toEqual([{ time: "2026-11-30", value: 143.9 }]);
    expect(library.series[4].data).toEqual([{ time: "2026-11-30", value: 8977, color: expect.any(String) }]);
    expect(library.series[5].data).toEqual([{ time: "2026-11-30", value: 3.54 }]);
    expect(library.series[7].data).toEqual([{ time: "2026-11-30", value: 58.33 }]);
    expect(library.series[9].data).toEqual([{ time: "2026-11-30", value: -0.5, color: expect.any(String) }]);
  });

  it("draws no volume pane for an index, so the indicator panes move up", () => {
    render(<CandleChart chart={index} />);

    expect(library.series.map((s) => [s.definition, s.pane])).toEqual([
      ["Candlestick", undefined],
      ["Line", undefined],
      ["Line", undefined],
      ["Line", undefined],
      ["Line", 1],
      ["Line", 1],
      ["Line", 2],
      ["Line", 2],
      ["Histogram", 3],
      ["Line", 3],
      ["Line", 3],
    ]);
  });

  it("draws on the dark theme", () => {
    render(<CandleChart chart={stock} />);

    const options = library.createChart.mock.calls[0][1] as {
      layout: unknown;
      grid: { vertLines: { color: string }; horzLines: { color: string } };
    };
    expect(options.layout).toEqual({
      textColor: CHART_THEME.text,
      background: { color: CHART_THEME.background },
      // The library's default separator is a light grey line that glares on a dark page.
      panes: { separatorColor: CHART_THEME.border, separatorHoverColor: CHART_THEME.grid },
    });
    expect(options.grid.vertLines.color).toBe(CHART_THEME.grid);
    expect(options.grid.horzLines.color).toBe(CHART_THEME.grid);
  });

  it("removes the chart when it leaves the page", () => {
    const { unmount } = render(<CandleChart chart={stock} />);

    unmount();

    expect(library.chart.remove).toHaveBeenCalledOnce();
  });

  it("reports the hovered day", () => {
    const onHover = vi.fn();
    render(<CandleChart chart={stock} onHover={onHover} />);
    const handler = library.chart.subscribeCrosshairMove.mock.calls[0][0] as (p: { time?: string }) => void;

    handler({ time: "2026-11-30" });
    handler({});

    expect(onHover.mock.calls).toEqual([["2026-11-30"], [null]]);
  });
});
