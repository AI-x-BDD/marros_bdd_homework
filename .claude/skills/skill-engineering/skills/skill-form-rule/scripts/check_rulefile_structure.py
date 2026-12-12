# /// script
# requires-python = ">=3.10"
# ///
"""替寫 RuleFile 的 Phase 1 Step 5，找出不符合骨架結構的地方：每個問題印成一行「檔案:行號: 問題」。"""
import argparse
import enum
import re
import sys
from pathlib import Path

RULE_HEADING = re.compile(r"^# Rule (\d+) - \S")
LEVEL_LINE = re.compile(r"^- Level：(MUST|SHOULD|MAY)$")
FENCE = re.compile(r"^(`{3,})(.*)$")


class ExitCode(enum.IntEnum):
    OK = 0
    RULEFILE_UNREADABLE = 3
    BAD_STRUCTURE = 4


def top_level_lines(text: str) -> tuple[list[tuple[int, str]], bool]:
    """Return the lines outside code blocks, and whether a code block is left open.

    A fence closes only with at least as many backticks, so an example that nests
    a code block inside a longer outer fence stays one block.
    """
    lines, fence = [], None
    for number, line in enumerate(text.split("\n"), start=1):
        match = FENCE.match(line)
        if match and fence is None:
            lines.append((number, line))
            fence = match.group(1)
        elif match and len(match.group(1)) >= len(fence) and match.group(2).strip() == "":
            lines.append((number, line))
            fence = None
        elif fence is None:
            lines.append((number, line))
    return lines, fence is not None


def check(path: Path, text: str) -> list[str]:
    lines, unclosed = top_level_lines(text)
    if unclosed:
        return [f"{path}:{len(text.splitlines())}: 有 code block 沒有關上"]
    problems = []
    headings = [(n, l) for n, l in lines if l.startswith("# ")]
    if not headings or not RULE_HEADING.match(headings[0][1]):
        problems.append(f"{path}:1: 第一個標題不是「# Rule 1 - 規則名稱」")
    preamble = [n for n, l in lines if headings and n < headings[0][0] and l.strip()]
    if preamble:
        problems.append(f"{path}:{preamble[0]}: 第一個「# Rule」之前有別的內容")
    bounds = [n for n, _ in headings] + [10**9]
    for index, (start, heading) in enumerate(headings):
        match = RULE_HEADING.match(heading)
        if not match or int(match.group(1)) != index + 1:
            problems.append(f"{path}:{start}: 標題應該是「# Rule {index + 1} - 規則名稱」")
        body = [(n, l) for n, l in lines if start < n < bounds[index + 1] and l.strip()]
        if not body or not LEVEL_LINE.match(body[0][1]):
            problems.append(f"{path}:{start}: 標題下第一行不是「- Level：MUST、SHOULD 或 MAY」")
        sections = [(i, l) for i, (n, l) in enumerate(body) if l.startswith("## ")]
        end = sections[0][0] if sections else len(body)
        requirements = [l for _, l in body[1:end] if l.startswith("- ") and not l.startswith("- 理由：")]
        if body and LEVEL_LINE.match(body[0][1]) and not requirements:
            problems.append(f"{path}:{start}: Level 之後沒有寫要求")
        if [l for _, l in sections] != ["## Good Example", "## Bad Example"]:
            problems.append(f"{path}:{start}: 示範的標題應該依序是 ## Good Example、## Bad Example")
            continue
        for i, name in sections:
            after = [l for _, l in body[i + 1:i + 3]]
            if len(after) < 2 or not after[0].startswith("- ") or not re.match(r"^`{3,}\S", after[1]):
                problems.append(f"{path}:{body[i][0]}: {name[3:]} 底下不是一行說明，再接標明語言的 code block")
    return problems


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("rulefiles", type=Path, nargs="+", help="要檢查的 RuleFile")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個問題")
    args = parser.parse_args()

    problems = []
    for path in args.rulefiles:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            reason = error.strerror if isinstance(error, OSError) else "不是 UTF-8"
            print(f"{path}: 讀不到檔案（{reason}）", file=sys.stderr)
            return ExitCode.RULEFILE_UNREADABLE
        problems.extend(check(path, text))
    for problem in problems[: args.max_problems]:
        print(problem)
    if len(problems) > args.max_problems:
        print(f"另有 {len(problems) - args.max_problems} 個問題未列出；需要時用 --max-problems 調高")
    return ExitCode.BAD_STRUCTURE if problems else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
