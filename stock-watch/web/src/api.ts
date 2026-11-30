export type Instrument = { code: string; name: string };

/** One day on the chart; prices are null when the stock had no board-lot trade. */
export type Bar = {
  date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  /** Lots (張); null for an index, whose source has no volume. */
  volume_lots: number | null;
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
