# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl>=3.1"]
# ///
"""替排產線工站的 Phase 1 Step 2，從工站表找出作業時間超過節拍時間的工站。"""
import argparse
import enum
import sys
from pathlib import Path

from openpyxl import load_workbook


class ExitCode(enum.IntEnum):
    OK = 0
    STATION_SHEET_NOT_FOUND = 3
    TASK_TIME_NOT_NUMERIC = 4


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("station_sheet", type=Path, help="工站表 xlsx，第一列是標題，欄位依序是工站、作業、作業時間（秒）")
    parser.add_argument("--takt-seconds", type=float, required=True, help="節拍時間（秒）")
    parser.add_argument("--max-stations", type=int, default=20, help="最多列出幾個工站")
    args = parser.parse_args()

    if not args.station_sheet.is_file():
        print(f"{args.station_sheet}: 找不到工站表", file=sys.stderr)
        return ExitCode.STATION_SHEET_NOT_FOUND
    sheet = load_workbook(args.station_sheet, read_only=True).active
    over = []
    for line, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        station, task, seconds = (tuple(row) + (None, None, None))[:3]
        if station is None:
            continue
        if not isinstance(seconds, (int, float)):
            print(f"{args.station_sheet} 第 {line} 列：作業時間不是數字", file=sys.stderr)
            return ExitCode.TASK_TIME_NOT_NUMERIC
        if seconds > args.takt_seconds:
            over.append((station, task, seconds))
    for station, task, seconds in over[: args.max_stations]:
        print(f"{station}\t{task}\t{seconds}")
    if len(over) > args.max_stations:
        print(f"另有 {len(over) - args.max_stations} 個工站未列出；需要時用 --max-stations 調高")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
