import { describe, expect, it, vi } from "vitest";
import {
  addToWatchlist,
  fetchDailyChart,
  fetchInstruments,
  fetchWatchlist,
  removeFromWatchlist,
  searchInstruments,
} from "./api";

function respond(status: number, body?: unknown) {
  return vi.fn().mockResolvedValue(new Response(body === undefined ? null : JSON.stringify(body), { status }));
}

describe("fetchInstruments", () => {
  it("returns the instruments the API lists", async () => {
    const fetcher = respond(200, [{ code: "TAIEX", name: "加權指數" }]);

    expect(await fetchInstruments(fetcher)).toEqual([{ code: "TAIEX", name: "加權指數" }]);
    expect(fetcher).toHaveBeenCalledWith("/api/instruments");
  });

  it("fails with the HTTP status when the API fails", async () => {
    await expect(fetchInstruments(respond(500, {}))).rejects.toThrow("HTTP 500");
  });
});

describe("fetchDailyChart", () => {
  it("returns the chart of one instrument", async () => {
    const chart = { code: "5483", name: "中美晶", bars: [] };
    const fetcher = respond(200, chart);

    expect(await fetchDailyChart("5483", fetcher)).toEqual(chart);
    expect(fetcher).toHaveBeenCalledWith("/api/instruments/5483/daily-bars");
  });

  it("fails with the API's reason for an unknown code", async () => {
    await expect(fetchDailyChart("9999", respond(404, { detail: "沒有 9999 的資料" }))).rejects.toThrow(
      "沒有 9999 的資料",
    );
  });

  it("escapes the code it puts in the URL", async () => {
    const fetcher = respond(200, { code: "", name: "", bars: [] });

    await fetchDailyChart("a/b", fetcher);

    expect(fetcher).toHaveBeenCalledWith("/api/instruments/a%2Fb/daily-bars");
  });
});

describe("watchlist", () => {
  it("reads the watchlist", async () => {
    const items = [{ code: "5483", name: "中美晶", date: "2026-11-30", close: 149, change: 7.5, change_percent: 5.3 }];
    const fetcher = respond(200, items);

    expect(await fetchWatchlist(fetcher)).toEqual(items);
    expect(fetcher).toHaveBeenCalledWith("/api/watchlist");
  });

  it("adds with PUT and removes with DELETE", async () => {
    const fetcher = respond(204);

    await addToWatchlist("5483", fetcher);
    await removeFromWatchlist("5483", fetcher);

    expect(fetcher.mock.calls).toEqual([
      ["/api/watchlist/5483", { method: "PUT" }],
      ["/api/watchlist/5483", { method: "DELETE" }],
    ]);
  });

  it("fails with the API's reason when a code cannot be added", async () => {
    await expect(addToWatchlist("9999", respond(404, { detail: "沒有 9999 的資料" }))).rejects.toThrow("沒有 9999 的資料");
  });
});

describe("searchInstruments", () => {
  it("returns the matches and how many there are in all", async () => {
    const found = { items: [{ code: "6274", name: "台燿" }], total: 1 };
    const fetcher = respond(200, found);

    expect(await searchInstruments("燿", fetcher)).toEqual(found);
    expect(fetcher).toHaveBeenCalledWith("/api/search?q=%E7%87%BF");
  });

  it("escapes what was typed", async () => {
    const fetcher = respond(200, { items: [], total: 0 });

    await searchInstruments("S&P 500", fetcher);

    expect(fetcher).toHaveBeenCalledWith("/api/search?q=S%26P%20500");
  });
});
