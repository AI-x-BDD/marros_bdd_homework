# /// script
# requires-python = ">=3.10"
# ///
"""替推送前的回寫，把 memo/ 底下記錄檔裡寫著「- commit：待回寫」的紀錄，填上新增那條紀錄的 commit。

紀錄以「## 」開頭的標題分段；從目前分支的歷史找出最早新增這個標題的 commit，換成它的 SHA。
所以要先壓縮好、提交好紀錄再回寫。印出每條填好的紀錄和找不到 commit 的紀錄。
"""
import argparse
import enum
import re
import subprocess
import sys
from pathlib import Path

PENDING = re.compile(r"^- commit：待回寫\s*$")


class ExitCode(enum.IntEnum):
    OK = 0
    FOLDER_NOT_FOUND = 3
    HISTORY_UNREADABLE = 4
    RECORD_COMMIT_NOT_FOUND = 5


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}：{result.stderr.strip()}")
    return result.stdout


def fill(files: list[Path], lines_out: list[str]) -> int:
    """Fill pending records in place; return how many found no commit."""
    found_by_heading: dict[str, str | None] = {}
    missing = 0
    for path in files:
        lines = path.read_text(encoding="utf-8").split("\n")
        heading = None
        changed = False
        for index, line in enumerate(lines):
            if line.startswith("## "):
                heading = line[3:].strip()
            elif heading and PENDING.match(line):
                if heading not in found_by_heading:
                    shas = git("log", "--reverse", "--format=%H", "-S", heading, "HEAD").split()
                    found_by_heading[heading] = git("rev-parse", "--short=10", shas[0]).strip() if shas else None
                sha = found_by_heading[heading]
                if sha:
                    lines[index] = f"- commit：{sha}"
                    changed = True
                    lines_out.append(f"{path}: {heading} → {sha}")
                else:
                    missing += 1
                    lines_out.append(f"{path}: {heading}：歷史裡找不到新增它的 commit，先提交這條紀錄")
        if changed:
            path.write_text("\n".join(lines), encoding="utf-8")
    return missing


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("roots", nargs="*", type=Path, default=[Path(".")], help="要找記錄檔的資料夾，預設是目前的資料夾")
    parser.add_argument("--name", default="優化紀錄.md", help="記錄檔的檔名，只找 memo/ 底下的")
    parser.add_argument("--max-lines", type=int, default=30, help="最多列出幾條紀錄")
    args = parser.parse_args()

    lost = [root for root in args.roots if not root.is_dir()]
    for root in lost:
        print(f"{root}: 找不到這個資料夾", file=sys.stderr)
    if lost:
        return ExitCode.FOLDER_NOT_FOUND

    lines_out: list[str] = []
    files = sorted({path.resolve() for root in args.roots for path in root.rglob(args.name) if path.parent.name == "memo"})
    try:
        missing = fill(files, lines_out)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return ExitCode.HISTORY_UNREADABLE

    if not lines_out:
        print("沒有待回寫的紀錄")
    for line in lines_out[: args.max_lines]:
        print(line)
    if len(lines_out) > args.max_lines:
        print(f"另有 {len(lines_out) - args.max_lines} 條未列出；需要時用 --max-lines 調高")
    return ExitCode.RECORD_COMMIT_NOT_FOUND if missing else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
