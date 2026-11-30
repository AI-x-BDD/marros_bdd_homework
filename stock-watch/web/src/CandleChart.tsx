import { CandlestickSeries, createChart, HistogramSeries, type MouseEventParams } from "lightweight-charts";
import { useEffect, useRef } from "react";
import type { DailyChart } from "./api";
import { hasVolume, timeToDate, toCandles, toVolumes } from "./chartData";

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
      layout: { textColor: "#333", background: { color: "#ffffff" } },
      grid: { vertLines: { color: "#f0f0f0" }, horzLines: { color: "#f0f0f0" } },
      timeScale: { borderColor: "#ddd" },
      rightPriceScale: { borderColor: "#ddd" },
    });
    api.addSeries(CandlestickSeries, { priceLineVisible: false }).setData(toCandles(chart.bars));
    if (hasVolume(chart.bars)) {
      api
        .addSeries(HistogramSeries, { priceFormat: { type: "volume" }, priceLineVisible: false, lastValueVisible: false }, 1)
        .setData(toVolumes(chart.bars));
    }
    api.subscribeCrosshairMove((param: MouseEventParams) => {
      onHover?.(param.time === undefined ? null : timeToDate(param.time));
    });
    api.timeScale().fitContent();
    return () => api.remove();
  }, [chart, onHover]);

  return <div className="chart" ref={container} />;
}
