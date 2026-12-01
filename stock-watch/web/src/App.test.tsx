import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("./CandleChart", () => ({
  CandleChart: ({ chart }: { chart: { code: string; bars: unknown[] } }) => (
    <div data-testid="chart">
      {chart.code}: {chart.bars.length} bars
    </div>
  ),
}));

import { App } from "./App";
import type { DailyChart, WatchItem } from "./api";
import { noIndicators } from "./testBars";

const charts: Record<string, DailyChart> = {
  TAIEX: {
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
        indicators: { ...noIndicators, ma5: 39150.12, bias5: -0.42, k: 58.33, d: 52.78, dif: 7.36, osc: 0.29 },
      },
    ],
  },
  "1259": {
    code: "1259",
    name: "安心",
    bars: [
      { date: "2026-11-27", open: 70.1, high: 71, low: 69.5, close: 69.8, volume_lots: 12, indicators: noIndicators },
      { date: "2026-11-30", open: null, high: null, low: null, close: null, volume_lots: 0, indicators: noIndicators },
    ],
  },
};

let watched: string[] = [];
const latest: Record<string, WatchItem> = {
  TAIEX: { code: "TAIEX", name: "加權指數", date: "2026-11-27", close: 39308.08, change: 156.27, change_percent: 0.4 },
  "1259": { code: "1259", name: "安心", date: "2026-11-30", close: null, change: null, change_percent: null },
};

const api = {
  fetchInstruments: vi.fn(async () => [
    { code: "TAIEX", name: "加權指數" },
    { code: "1259", name: "安心" },
  ]),
  searchInstruments: vi.fn(async (query: string) => {
    const items = [{ code: "1259", name: "安心" }].filter((i) => i.code.startsWith(query) || i.name.includes(query));
    return { items, total: items.length };
  }),
  fetchWatchlist: vi.fn(async () => watched.map((code) => latest[code])),
  addToWatchlist: vi.fn(async (code: string) => {
    if (!watched.includes(code)) watched.push(code);
  }),
  removeFromWatchlist: vi.fn(async (code: string) => {
    watched = watched.filter((c) => c !== code);
  }),
  fetchDailyChart: vi.fn(async (code: string) => {
    const chart = charts[code];
    if (!chart) throw new Error(`沒有 ${code} 的資料`);
    return chart;
  }),
};

beforeEach(() => {
  window.history.replaceState(null, "", "/");
  watched = [];
  vi.clearAllMocks();
});
afterEach(cleanup);

describe("App", () => {
  it("opens the first instrument, TAIEX, and shows its latest day", async () => {
    render(<App api={api} />);

    expect(await screen.findByRole("heading", { name: "TAIEX 加權指數" })).toBeTruthy();
    // The search box replaced the dropdown: nothing is listed until something is typed.
    expect((screen.getByRole("combobox", { name: "商品" }) as HTMLInputElement).value).toBe("");
    expect(screen.queryByRole("listbox")).toBeNull();
    expect(screen.getByText("39,308.08")).toBeTruthy();
    expect(screen.queryByText("量（張）")).toBeNull();
  });

  it("shows the latest day's indicators, with – where there is not enough history", async () => {
    render(<App api={api} />);
    await screen.findByRole("heading", { name: "TAIEX 加權指數" });

    expect(screen.getByText("MA5").nextSibling?.textContent).toBe("39,150.12");
    expect(screen.getByText("MA20").nextSibling?.textContent).toBe("–");
    expect(screen.getByText("BIAS5").nextSibling?.textContent).toBe("-0.42");
    expect(screen.getByText("K").nextSibling?.textContent).toBe("58.33");
    expect(screen.getByText("D").nextSibling?.textContent).toBe("52.78");
    expect(screen.getByText("DIF").nextSibling?.textContent).toBe("7.36");
    expect(screen.getByText("MACD").nextSibling?.textContent).toBe("–");
    expect(screen.getByText("OSC").nextSibling?.textContent).toBe("0.29");
  });

  it("opens a stock found with the search box and remembers it in the address", async () => {
    render(<App api={api} />);
    await screen.findByRole("heading", { name: "TAIEX 加權指數" });

    fireEvent.change(screen.getByRole("combobox", { name: "商品" }), { target: { value: "安" } });
    fireEvent.mouseDown(await screen.findByRole("option", { name: "1259 安心" }));

    expect(await screen.findByRole("heading", { name: "1259 安心" })).toBeTruthy();
    expect(window.location.hash).toBe("#/1259");
    expect(screen.getByTestId("chart").textContent).toBe("1259: 2 bars");
    expect(screen.getByText("沒有整股成交")).toBeTruthy();
    expect(screen.getByText("量（張）")).toBeTruthy();
  });

  it("opens the instrument named in the address", async () => {
    window.location.hash = "#/1259";

    render(<App api={api} />);

    expect(await screen.findByRole("heading", { name: "1259 安心" })).toBeTruthy();
  });

  it("follows a code typed into the address", async () => {
    render(<App api={api} />);
    await screen.findByRole("heading", { name: "TAIEX 加權指數" });

    window.location.hash = "#/1259";

    expect(await screen.findByRole("heading", { name: "1259 安心" })).toBeTruthy();
  });

  it("says when there is no data for the code", async () => {
    window.location.hash = "#/9999";

    render(<App api={api} />);

    expect((await screen.findByRole("alert")).textContent).toBe("沒有 9999 的資料");
    expect(screen.queryByTestId("chart")).toBeNull();
  });

  it("adds the open instrument to the watchlist once", async () => {
    render(<App api={api} />);
    await screen.findByRole("heading", { name: "TAIEX 加權指數" });
    const add = screen.getByRole("button", { name: "加入自選" });

    fireEvent.click(add);

    expect(await screen.findByRole("button", { name: "移除 TAIEX" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "已在自選" }).hasAttribute("disabled")).toBe(true);
    expect(api.addToWatchlist).toHaveBeenCalledWith("TAIEX");
  });

  it("removes an item and opens another from the watchlist", async () => {
    watched = ["TAIEX", "1259"];
    render(<App api={api} />);
    await screen.findByRole("heading", { name: "TAIEX 加權指數" });

    fireEvent.click(await screen.findByRole("button", { name: "1259 安心" }));
    expect(await screen.findByRole("heading", { name: "1259 安心" })).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "移除 TAIEX" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: "移除 TAIEX" })).toBeNull());
    expect(api.removeFromWatchlist).toHaveBeenCalledWith("TAIEX");
  });
});
