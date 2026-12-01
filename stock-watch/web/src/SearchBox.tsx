import { type KeyboardEvent, useEffect, useRef, useState } from "react";
import type { SearchResult } from "./api";

type Props = {
  search: (query: string) => Promise<SearchResult>;
  onOpen: (code: string) => void;
};

const optionId = (index: number) => `search-option-${index}`;

/** Type a code or a name; matches drop down below. Arrow keys and Enter work as well as clicks. */
export function SearchBox({ search, onOpen }: Props) {
  const [query, setQuery] = useState("");
  const [found, setFound] = useState<SearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  // Answers can come back out of order; only the one for the latest query is shown.
  const latest = useRef("");
  // While a Chinese input method is composing, the box holds phonetic symbols, not the query.
  const composing = useRef(false);

  const items = found?.items ?? [];
  const more = found ? found.total - found.items.length : 0;

  useEffect(() => {
    if (active >= 0) document.getElementById(optionId(active))?.scrollIntoView?.({ block: "nearest" });
  }, [active]);

  const lookUp = (text: string) => {
    latest.current = text;
    setActive(-1);
    if (text.trim() === "") {
      setFound(null);
      setError(null);
      setOpen(false);
      return;
    }
    search(text).then(
      (result) => {
        if (latest.current !== text) return;
        setFound(result);
        setError(null);
        setOpen(true);
      },
      (reason: Error) => {
        if (latest.current !== text) return;
        setFound(null);
        setError(reason.message);
        setOpen(true);
      },
    );
  };

  const choose = (code: string) => {
    latest.current = "";
    setQuery("");
    setFound(null);
    setOpen(false);
    setActive(-1);
    onOpen(code);
  };

  const onKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    // Enter also confirms a character in the input method; that must not open anything.
    if (composing.current || event.nativeEvent.isComposing) return;
    if (event.key === "ArrowDown" && items.length > 0) {
      event.preventDefault();
      setOpen(true);
      setActive((index) => Math.min(index + 1, items.length - 1));
    } else if (event.key === "ArrowUp" && items.length > 0) {
      event.preventDefault();
      setActive((index) => Math.max(index - 1, 0));
    } else if (event.key === "Enter" && open && items.length > 0) {
      event.preventDefault();
      choose((items[active] ?? items[0]).code);
    } else if (event.key === "Escape") {
      setOpen(false);
      setActive(-1);
    }
  };

  return (
    <div className="search">
      <input
        type="search"
        role="combobox"
        aria-label="商品"
        aria-autocomplete="list"
        aria-expanded={open}
        aria-controls="search-results"
        aria-activedescendant={open && active >= 0 ? optionId(active) : undefined}
        placeholder="代號或名稱"
        autoComplete="off"
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          if (!composing.current) lookUp(event.target.value);
        }}
        onCompositionStart={() => {
          composing.current = true;
        }}
        onCompositionEnd={(event) => {
          composing.current = false;
          lookUp(event.currentTarget.value);
        }}
        onKeyDown={onKeyDown}
        onFocus={() => found && setOpen(true)}
        onBlur={() => setOpen(false)}
      />
      {open && (
        <div className="search-results">
          {error ? (
            <p role="alert">{error}</p>
          ) : items.length === 0 ? (
            <p className="search-note">找不到符合的商品</p>
          ) : (
            <ul id="search-results" role="listbox" aria-label="符合的商品">
              {items.map((item, index) => (
                <li
                  key={item.code}
                  id={optionId(index)}
                  role="option"
                  aria-selected={index === active}
                  // mousedown, not click: a click would blur the box first and close the list.
                  onMouseDown={(event) => {
                    event.preventDefault();
                    choose(item.code);
                  }}
                >
                  <span className="search-code">{item.code}</span> {item.name}
                </li>
              ))}
            </ul>
          )}
          {more > 0 && <p className="search-note">還有 {more} 筆，多打幾個字縮小範圍</p>}
        </div>
      )}
    </div>
  );
}
