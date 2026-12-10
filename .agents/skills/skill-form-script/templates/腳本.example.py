# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl>=3.1"]
# ///
"""替排產線工站的第 2 步，從工站表找出作業時間超過節拍時間的工站。

執行：uv run scripts/check_takt_time.py line-a/工站表.xlsx --takt-seconds 45
沒有 uv：建一個虛擬環境，把裡面的 pip 升到 26.0 以上，用 pip install --requirements-from-script scripts/check_takt_time.py 裝好依賴，再用這個環境的 python 執行
"""
import argparse
import sys
from pathlib import Path

from openpyxl import load_workbook


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("station_sheet", type=Path, help="工站表 xlsx，第一列是標題，欄位依序是工站、作業、作業時間（秒）")
    parser.add_argument("--takt-seconds", type=float, required=True, help="節拍時間（秒）")
    parser.add_argument("--max-stations", type=int, default=20, help="最多列出幾個工站")
    args = parser.parse_args()

    if not args.station_sheet.is_file():
        print(f"{args.station_sheet}: 找不到工站表", file=sys.stderr)
        return 1
    sheet = load_workbook(args.station_sheet, read_only=True).active
    over = []
    for line, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        station, task, seconds = (tuple(row) + (None, None, None))[:3]
        if station is None:
            continue
        if not isinstance(seconds, (int, float)):
            print(f"{args.station_sheet} 第 {line} 列：作業時間不是數字", file=sys.stderr)
            return 1
        if seconds > args.takt_seconds:
            over.append((station, task, seconds))
    for station, task, seconds in over[: args.max_stations]:
        print(f"{station}\t{task}\t{seconds}")
    if len(over) > args.max_stations:
        print(f"另有 {len(over) - args.max_stations} 個工站未列出；需要時用 --max-stations 調高")
    return 0


if __name__ == "__main__":
    sys.exit(main())
