import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { WatchItem } from "./api";
import { Watchlist } from "./Watchlist";

const items: WatchItem[] = [
  { code: "5483", name: "中美晶", date: "2026-11-30", close: 149, change: 7.5, change_percent: 5.3 },
  { code: "1259", name: "安心", date: "2026-11-30", close: null, change: null, change_percent: null },
];

afterEach(cleanup);

describe("Watchlist", () => {
  it("shows each item's latest close, change and change percent, coloured by direction", () => {
    render(<Watchlist items={items} current="5483" onOpen={vi.fn()} onRemove={vi.fn()} />);

    const rows = screen.getAllByRole("row").slice(1);
    expect(rows.map((row) => within(row).getAllByRole("cell").map((cell) => cell.textContent))).toEqual([
      ["5483 中美晶", "2026-11-30", "149.00", "+7.50", "+5.30%", "移除"],
      ["1259 安心", "2026-11-30", "–", "–", "–", "移除"],
    ]);
    expect(within(rows[0]).getByText("+7.50").className).toBe("up");
    expect(rows[0].getAttribute("aria-current")).toBe("true");
  });

  it("opens an item's chart when it is clicked", () => {
    const onOpen = vi.fn();
    render(<Watchlist items={items} current={null} onOpen={onOpen} onRemove={vi.fn()} />);

    fireEvent.click(screen.getByRole("button", { name: "1259 安心" }));

    expect(onOpen).toHaveBeenCalledWith("1259");
  });

  it("removes an item", () => {
    const onRemove = vi.fn();
    render(<Watchlist items={items} current={null} onOpen={vi.fn()} onRemove={onRemove} />);

    fireEvent.click(screen.getByRole("button", { name: "移除 5483" }));

    expect(onRemove).toHaveBeenCalledWith("5483");
  });

  it("says when nothing has been added yet", () => {
    render(<Watchlist items={[]} current={null} onOpen={vi.fn()} onRemove={vi.fn()} />);

    expect(screen.getByText("還沒有加入任何一檔")).toBeTruthy();
  });
});
