import { describe, expect, it, vi } from "vitest";
import { fetchDailyChart, fetchInstruments } from "./api";

function respond(status: number, body: unknown) {
  return vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status }));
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
