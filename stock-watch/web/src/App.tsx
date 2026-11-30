import { useCallback, useEffect, useState } from "react";
import { CandleChart } from "./CandleChart";
import { type Bar, type DailyChart, fetchDailyChart, fetchInstruments, type Instrument } from "./api";
import { formatLots, formatPrice, hasVolume, INDICATOR_PANES, type LineSpec, MOVING_AVERAGES } from "./chartData";

type Api = {
  fetchInstruments: () => Promise<Instrument[]>;
  fetchDailyChart: (code: string) => Promise<DailyChart>;
};

const defaultApi: Api = { fetchInstruments: () => fetchInstruments(), fetchDailyChart: (code) => fetchDailyChart(code) };

function codeInAddress(): string | null {
  const match = /^#\/(.+)$/.exec(window.location.hash);
  return match ? decodeURIComponent(match[1]) : null;
}

export function App({ api = defaultApi }: { api?: Api }) {
  const [instruments, setInstruments] = useState<Instrument[]>([]);
  const [code, setCode] = useState<string | null>(codeInAddress);
  const [chart, setChart] = useState<DailyChart | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [hovered, setHovered] = useState<string | null>(null);

  useEffect(() => {
    api.fetchInstruments().then(
      (list) => {
        setInstruments(list);
        setCode((current) => current ?? list[0]?.code ?? null);
      },
      (reason: Error) => setError(reason.message),
    );
  }, [api]);

  useEffect(() => {
    // An address without a code keeps the current chart rather than blanking the page.
    const follow = () => {
      const next = codeInAddress();
      if (next !== null) setCode(next);
    };
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, []);

  useEffect(() => {
    if (code === null) return;
    let current = true;
    setError(null);
    api.fetchDailyChart(code).then(
      (loaded) => current && setChart(loaded),
      (reason: Error) => {
        if (!current) return;
        setChart(null);
        setError(reason.message);
      },
    );
    return () => {
      current = false;
    };
  }, [api, code]);

  const choose = (next: string) => {
    window.location.hash = `/${encodeURIComponent(next)}`;
    setCode(next);
  };
  const onHover = useCallback((date: string | null) => setHovered(date), []);
  const shown = chart?.bars.find((bar) => bar.date === hovered) ?? chart?.bars.at(-1);

  return (
    <div className="page">
      <header>
        <label>
          商品
          <select value={code ?? ""} onChange={(event) => choose(event.target.value)}>
            {instruments.map((i) => (
              <option key={i.code} value={i.code}>
                {i.code} {i.name}
              </option>
            ))}
          </select>
        </label>
      </header>
      {error && <p role="alert">{error}</p>}
      {chart && !error && (
        <main>
          <h1>
            {chart.code} {chart.name}
          </h1>
          {shown && <Legend bar={shown} showVolume={hasVolume(chart.bars)} />}
          {shown && <IndicatorLegend bar={shown} lines={MOVING_AVERAGES} />}
          {shown &&
            INDICATOR_PANES.map((pane) => (
              <IndicatorLegend
                key={pane.title}
                bar={shown}
                lines={pane.histogram ? [...pane.lines, { ...pane.histogram, color: "#777" }] : pane.lines}
              />
            ))}
          <CandleChart chart={chart} onHover={onHover} />
        </main>
      )}
    </div>
  );
}

function Legend({ bar, showVolume }: { bar: Bar; showVolume: boolean }) {
  const traded = bar.close !== null;
  return (
    <dl className="legend">
      <dt>日期</dt>
      <dd>{bar.date}</dd>
      {traded ? (
        <>
          <dt>開</dt>
          <dd>{formatPrice(bar.open)}</dd>
          <dt>高</dt>
          <dd>{formatPrice(bar.high)}</dd>
          <dt>低</dt>
          <dd>{formatPrice(bar.low)}</dd>
          <dt>收</dt>
          <dd>{formatPrice(bar.close)}</dd>
        </>
      ) : (
        <dd>沒有整股成交</dd>
      )}
      {showVolume && (
        <>
          <dt>量（張）</dt>
          <dd>{formatLots(bar.volume_lots)}</dd>
        </>
      )}
    </dl>
  );
}

function IndicatorLegend({ bar, lines }: { bar: Bar; lines: LineSpec[] }) {
  return (
    <dl className="legend">
      {lines.map((line) => (
        <div key={line.name} className="legend-item">
          <dt style={{ color: line.color }}>{line.label}</dt>
          <dd>{formatPrice(bar.indicators[line.name])}</dd>
        </div>
      ))}
    </dl>
  );
}
