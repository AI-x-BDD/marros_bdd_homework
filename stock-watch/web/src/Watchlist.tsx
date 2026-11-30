import type { WatchItem } from "./api";
import { changeClass, formatChange, formatPercent, formatPrice } from "./chartData";

type Props = {
  items: WatchItem[];
  current: string | null;
  onOpen: (code: string) => void;
  onRemove: (code: string) => void;
};

export function Watchlist({ items, current, onOpen, onRemove }: Props) {
  return (
    <section className="watchlist" aria-labelledby="watchlist-title">
      <h2 id="watchlist-title">自選清單</h2>
      {items.length === 0 ? (
        <p className="empty">還沒有加入任何一檔</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>商品</th>
              <th>日期</th>
              <th>收盤</th>
              <th>漲跌</th>
              <th>漲跌幅</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.code} aria-current={item.code === current ? "true" : undefined}>
                <td>
                  <button type="button" className="open" onClick={() => onOpen(item.code)}>
                    {item.code} {item.name}
                  </button>
                </td>
                <td>{item.date}</td>
                <td>{formatPrice(item.close)}</td>
                <td className={changeClass(item.change)}>{formatChange(item.change)}</td>
                <td className={changeClass(item.change_percent)}>{formatPercent(item.change_percent)}</td>
                <td>
                  <button type="button" aria-label={`移除 ${item.code}`} onClick={() => onRemove(item.code)}>
                    移除
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
