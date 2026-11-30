export type Instrument = { code: string; name: string };

/** Computed by the backend from exact prices and rounded to two decimals; null until there is enough history. */
export type Indicators = {
  ma5: number | null;
  ma10: number | null;
  ma20: number | null;
  bias5: number | null;
  bias10: number | null;
  k: number | null;
  d: number | null;
  dif: number | null;
  macd: number | null;
  osc: number | null;
};

export type IndicatorName = keyof Indicators;

/** One day on the chart; prices are null when the stock had no board-lot trade. */
export type Bar = {
  date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  /** Lots (張); null for an index, whose source has no volume. */
  volume_lots: number | null;
  indicators: Indicators;
};

export type DailyChart = { code: string; name: string; bars: Bar[] };

type Fetcher = (url: string) => Promise<Response>;

export async function fetchInstruments(fetcher: Fetcher = fetch): Promise<Instrument[]> {
  return read(await fetcher("/api/instruments"));
}

export async function fetchDailyChart(code: string, fetcher: Fetcher = fetch): Promise<DailyChart> {
  return read(await fetcher(`/api/instruments/${encodeURIComponent(code)}/daily-bars`));
}

async function read<T>(response: Response): Promise<T> {
  if (response.ok) return response.json() as Promise<T>;
  // The API words its 404s for the user, e.g. 沒有 9999 的資料.
  const body = await response.json().catch(() => ({}));
  throw new Error(typeof body.detail === "string" ? body.detail : `HTTP ${response.status}`);
}
