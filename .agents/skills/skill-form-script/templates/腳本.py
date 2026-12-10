# /// script
# requires-python = ">={{最低支援的 Python 版本}}"
# dependencies = [{{第三方套件和版本範圍；只用標準函式庫時整行拿掉}}]
# ///
"""{{這支腳本替哪一步做什麼}}

執行：uv run scripts/{{腳本檔名}} {{執行時傳入的參數}}
沒有 uv：{{沒有 uv 時怎麼執行}}
"""
import argparse
import sys
{{其他要匯入的模組；用不到時整行拿掉}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    {{參數的定義}}
    args = parser.parse_args()

    {{處理的程式}}
    return 0


if __name__ == "__main__":
    sys.exit(main())
