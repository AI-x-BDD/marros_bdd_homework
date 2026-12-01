import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { SearchResult } from "./api";
import { SearchBox } from "./SearchBox";

const twos: SearchResult = {
  items: [
    { code: "2035", name: "唐榮" },
    { code: "2061", name: "風青" },
    { code: "2330", name: "台積電" },
  ],
  total: 3,
};

function setUp(search = vi.fn(async (_query: string): Promise<SearchResult> => twos)) {
  const onOpen = vi.fn();
  render(<SearchBox search={search} onOpen={onOpen} />);
  return { input: screen.getByRole("combobox", { name: "商品" }), search, onOpen };
}

function optionTexts() {
  return screen.queryAllByRole("option").map((option) => option.textContent);
}

afterEach(cleanup);

describe("SearchBox", () => {
  it("lists matches with code and name while typing", async () => {
    const { input, search } = setUp();

    fireEvent.change(input, { target: { value: "2" } });

    expect(await screen.findByRole("listbox")).toBeTruthy();
    expect(optionTexts()).toEqual(["2035 唐榮", "2061 風青", "2330 台積電"]);
    expect(search).toHaveBeenCalledWith("2");
    expect(input.getAttribute("aria-expanded")).toBe("true");
  });

  it("opens a clicked match and clears the box", async () => {
    const { input, onOpen } = setUp();
    fireEvent.change(input, { target: { value: "2" } });

    fireEvent.mouseDown(await screen.findByRole("option", { name: "2061 風青" }));

    expect(onOpen).toHaveBeenCalledWith("2061");
    expect((input as HTMLInputElement).value).toBe("");
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("moves with the arrow keys and opens the highlighted match with Enter", async () => {
    const { input, onOpen } = setUp();
    fireEvent.change(input, { target: { value: "2" } });
    await screen.findByRole("listbox");

    fireEvent.keyDown(input, { key: "ArrowDown" });
    fireEvent.keyDown(input, { key: "ArrowDown" });
    fireEvent.keyDown(input, { key: "ArrowDown" });
    fireEvent.keyDown(input, { key: "ArrowUp" });

    const highlighted = screen.getByRole("option", { selected: true });
    expect(highlighted.textContent).toBe("2061 風青");
    expect(input.getAttribute("aria-activedescendant")).toBe(highlighted.id);

    fireEvent.keyDown(input, { key: "Enter" });
    expect(onOpen).toHaveBeenCalledWith("2061");
  });

  it("opens the first match on Enter when nothing is highlighted", async () => {
    const { input, onOpen } = setUp();
    fireEvent.change(input, { target: { value: "2" } });
    await screen.findByRole("listbox");

    fireEvent.keyDown(input, { key: "Enter" });

    expect(onOpen).toHaveBeenCalledWith("2035");
  });

  it("closes the list with Escape", async () => {
    const { input } = setUp();
    fireEvent.change(input, { target: { value: "2" } });
    await screen.findByRole("listbox");

    fireEvent.keyDown(input, { key: "Escape" });

    expect(screen.queryByRole("listbox")).toBeNull();
    expect(input.getAttribute("aria-expanded")).toBe("false");
  });

  it("says so when nothing matches", async () => {
    setUp(vi.fn(async () => ({ items: [], total: 0 })));

    fireEvent.change(screen.getByRole("combobox"), { target: { value: "蘋果" } });

    expect(await screen.findByText("找不到符合的商品")).toBeTruthy();
    expect(optionTexts()).toEqual([]);
  });

  it("tells how many more matched beyond the list", async () => {
    setUp(vi.fn(async () => ({ ...twos, total: 13 })));

    fireEvent.change(screen.getByRole("combobox"), { target: { value: "2" } });

    expect(await screen.findByText("還有 10 筆，多打幾個字縮小範圍")).toBeTruthy();
  });

  it("does not search an empty box", () => {
    const { input, search } = setUp();

    fireEvent.change(input, { target: { value: "  " } });

    expect(search).not.toHaveBeenCalled();
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("shows only the answer to the latest query when answers arrive out of order", async () => {
    const pending: Record<string, (result: SearchResult) => void> = {};
    const search = vi.fn((query: string) => new Promise<SearchResult>((resolve) => (pending[query] = resolve)));
    const { input } = setUp(search);

    fireEvent.change(input, { target: { value: "2" } });
    fireEvent.change(input, { target: { value: "23" } });
    await act(async () => pending["23"]({ items: [{ code: "2330", name: "台積電" }], total: 1 }));
    await act(async () => pending["2"](twos));

    expect(optionTexts()).toEqual(["2330 台積電"]);
  });

  it("waits for the input method to finish a character before searching", async () => {
    const { input, search, onOpen } = setUp();

    fireEvent.compositionStart(input);
    fireEvent.change(input, { target: { value: "ㄊㄞˊ" } });
    fireEvent.keyDown(input, { key: "Enter", isComposing: true });
    expect(search).not.toHaveBeenCalled();
    expect(onOpen).not.toHaveBeenCalled();

    fireEvent.change(input, { target: { value: "台" } });
    fireEvent.compositionEnd(input);

    expect(await screen.findByRole("listbox")).toBeTruthy();
    expect(search).toHaveBeenCalledWith("台");
    expect(onOpen).not.toHaveBeenCalled();
  });

  it("does not open a match when Enter only confirms a character", async () => {
    const { input, onOpen } = setUp();
    fireEvent.change(input, { target: { value: "2" } });
    await screen.findByRole("listbox");

    fireEvent.compositionStart(input);
    fireEvent.keyDown(input, { key: "Enter", isComposing: true });

    expect(onOpen).not.toHaveBeenCalled();
  });

  it("shows why the search failed", async () => {
    setUp(vi.fn(async () => Promise.reject(new Error("HTTP 500"))));

    fireEvent.change(screen.getByRole("combobox"), { target: { value: "2" } });

    expect((await screen.findByRole("alert")).textContent).toBe("HTTP 500");
  });
});
