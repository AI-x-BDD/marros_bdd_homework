import {
  CandlestickSeries,
  createChart,
  HistogramSeries,
  type IChartApi,
  LineSeries,
  type MouseEventParams,
} from "lightweight-charts";
import { useEffect, useRef } from "react";
import type { DailyChart } from "./api";
import {
  CHART_THEME,
  hasVolume,
  INDICATOR_PANES,
  type LineSpec,
  MOVING_AVERAGES,
  timeToDate,
  toCandles,
  toHistogram,
  toLine,
  toVolumes,
} from "./chartData";

type Props = {
  chart: DailyChart;
  /** Called with the hovered day, or null when the pointer leaves the bars. */
  onHover?: (date: string | null) => void;
};

export function CandleChart({ chart, onHover }: Props) {
  const container = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!container.current) return;
    // Rebuilt per instrument: a stock has a volume pane, an index does not.
    const api = createChart(container.current, {
      autoSize: true,
      layout: {
        textColor: CHART_THEME.text,
        background: { color: CHART_THEME.background },
        panes: { separatorColor: CHART_THEME.border, separatorHoverColor: CHART_THEME.grid },
      },
      grid: { vertLines: { color: CHART_THEME.grid }, horzLines: { color: CHART_THEME.grid } },
      timeScale: { borderColor: CHART_THEME.border },
      rightPriceScale: { borderColor: CHART_THEME.border },
    });
    api.addSeries(CandlestickSeries, { priceLineVisible: false }).setData(toCandles(chart.bars));
    for (const line of MOVING_AVERAGES) drawLine(api, chart, line);
    let pane = 0;
    if (hasVolume(chart.bars)) {
      pane += 1;
      api
        .addSeries(HistogramSeries, { priceFormat: { type: "volume" }, priceLineVisible: false, lastValueVisible: false }, pane)
        .setData(toVolumes(chart.bars));
    }
    for (const indicatorPane of INDICATOR_PANES) {
      pane += 1;
      // Bars first, so the lines are drawn over them.
      if (indicatorPane.histogram) {
        api
          .addSeries(HistogramSeries, { priceLineVisible: false, lastValueVisible: false }, pane)
          .setData(toHistogram(chart.bars, indicatorPane.histogram.name));
      }
      for (const line of indicatorPane.lines) drawLine(api, chart, line, pane);
    }
    // The candles get most of the height; each pane below shares the rest.
    api.panes()[0]?.setStretchFactor(3);
    api.subscribeCrosshairMove((param: MouseEventParams) => {
      onHover?.(param.time === undefined ? null : timeToDate(param.time));
    });
    api.timeScale().fitContent();
    return () => api.remove();
  }, [chart, onHover]);

  return <div className="chart" ref={container} />;
}

function drawLine(api: IChartApi, chart: DailyChart, line: LineSpec, pane?: number) {
  api
    .addSeries(
      LineSeries,
      { color: line.color, lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false },
      pane,
    )
    .setData(toLine(chart.bars, line.name));
}
