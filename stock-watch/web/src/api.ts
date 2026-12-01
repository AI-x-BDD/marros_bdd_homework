export type Instrument = { code: string; name: string };

/** The first matches for a search, and how many matched in all. */
export type SearchResult = { items: Instrument[]; total: number };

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

/** The latest stored day of a watched instrument; close and change are null when that day had no board-lot trade. */
export type WatchItem = {
  code: string;
  name: string;
  date: string;
  close: number | null;
  change: number | null;
  change_percent: number | null;
};

type Fetcher = (url: string, init?: RequestInit) => Promise<Response>;

export async function fetchInstruments(fetcher: Fetcher = fetch): Promise<Instrument[]> {
  return read(await fetcher("/api/instruments"));
}

export async function searchInstruments(query: string, fetcher: Fetcher = fetch): Promise<SearchResult> {
  return read(await fetcher(`/api/search?q=${encodeURIComponent(query)}`));
}

export async function fetchDailyChart(code: string, fetcher: Fetcher = fetch): Promise<DailyChart> {
  return read(await fetcher(`/api/instruments/${encodeURIComponent(code)}/daily-bars`));
}

export async function fetchWatchlist(fetcher: Fetcher = fetch): Promise<WatchItem[]> {
  return read(await fetcher("/api/watchlist"));
}

export async function addToWatchlist(code: string, fetcher: Fetcher = fetch): Promise<void> {
  await succeed(await fetcher(watchlistUrl(code), { method: "PUT" }));
}

export async function removeFromWatchlist(code: string, fetcher: Fetcher = fetch): Promise<void> {
  await succeed(await fetcher(watchlistUrl(code), { method: "DELETE" }));
}

function watchlistUrl(code: string): string {
  return `/api/watchlist/${encodeURIComponent(code)}`;
}

async function read<T>(response: Response): Promise<T> {
  await succeed(response);
  return response.json() as Promise<T>;
}

async function succeed(response: Response): Promise<void> {
  if (response.ok) return;
  // The API words its 404s for the user, e.g. 沒有 9999 的資料.
  const body = await response.json().catch(() => ({}));
  throw new Error(typeof body.detail === "string" ? body.detail : `HTTP ${response.status}`);
}
