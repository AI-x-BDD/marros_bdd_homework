# /// script
# requires-python = ">={{最低支援的 Python 版本}}"
# dependencies = [{{第三方套件和版本範圍；只用標準函式庫時整行拿掉}}]
# ///
"""{{這支腳本替哪一步做什麼}}"""
import argparse
import enum
import sys
{{其他要匯入的模組；用不到時整行拿掉}}


class ExitCode(enum.IntEnum):
    OK = 0
    {{失敗的名稱}} = {{從 3 起的數字}}


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    {{參數的定義}}
    args = parser.parse_args()

    {{處理的程式}}
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
