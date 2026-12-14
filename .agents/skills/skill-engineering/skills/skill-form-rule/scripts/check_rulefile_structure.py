# /// script
# requires-python = ">=3.10"
# ///
"""替寫 RuleFile 的 Phase 1 Step 7，找出不符合骨架結構的地方，包括規則的分工圖與示範的說明行：每個問題印成一行「檔案:行號: 問題」。"""
import argparse
import enum
import re
import sys
from pathlib import Path

RULE_HEADING = re.compile(r"^# Rule (\d+) - \S")
LEVEL_LINE = re.compile(r"^- Level：(MUST|SHOULD|MAY)$")
FENCE = re.compile(r"^(`{3,})(.*)$")
DIVISION_HEADING = "# 規則的分工"
RULE_REF = re.compile(r"\bRule (\d+)\b")
CASE_LINE = re.compile(r"^- 情境：\S")
GOOD_SUB = re.compile(r"^  - 符合：\S")
BAD_SUB = re.compile(r"^  - (違反|後果)：\S")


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


def division_problems(path: Path, raw: list[str], start: int, stop: int, rule_count: int) -> list[str]:
    """The 規則的分工 section holds one mermaid block naming every rule exactly once."""
    section = raw[start:stop - 1]
    opener = next((i for i, line in enumerate(section) if line.startswith("```mermaid")), None)
    if opener is None:
        return [f"{path}:{start}: 「# 規則的分工」底下沒有 mermaid 的 code block"]
    closer = next((i for i in range(opener + 1, len(section)) if re.match(r"^`{3,}\s*$", section[i])), len(section))
    graph = "\n".join(section[opener + 1:closer])
    problems = []
    counts = {}
    for number in RULE_REF.findall(graph):
        counts[int(number)] = counts.get(int(number), 0) + 1
    for number in range(1, rule_count + 1):
        if counts.get(number, 0) != 1:
            problems.append(f"{path}:{start}: 分工圖上的 Rule {number} 出現 {counts.get(number, 0)} 次，應該恰好一次")
    for number in sorted(set(counts) - set(range(1, rule_count + 1))):
        problems.append(f"{path}:{start}: 分工圖上有不存在的 Rule {number}")
    return problems


def example_problems(path: Path, body: list[tuple[int, str]], i: int, name: str) -> list[str]:
    """An example section is a 情境 line, its 符合 or 違反/後果 lines one level down, then a fenced body."""
    lines = []
    j = i + 1
    while j < len(body) and not FENCE.match(body[j][1]):
        lines.append(body[j][1])
        j += 1
    sub = GOOD_SUB if name == "Good Example" else BAD_SUB
    must = "符合" if name == "Good Example" else "違反"
    if not lines or not CASE_LINE.match(lines[0]):
        return [f"{path}:{body[i][0]}: {name} 底下第一行不是「- 情境：」"]
    if any(not sub.match(line) for line in lines[1:]) or not any(line.startswith(f"  - {must}：") for line in lines[1:]):
        allowed = "「  - 符合：」" if name == "Good Example" else "「  - 違反：」，可再加「  - 後果：」"
        return [f"{path}:{body[i][0]}: {name} 的「- 情境：」底下應該是 {allowed}"]
    if j >= len(body) or not re.match(r"^`{3,}\S", body[j][1]):
        return [f"{path}:{body[i][0]}: {name} 的說明之後不是標明語言的 code block"]
    return []


def check(path: Path, text: str) -> list[str]:
    lines, unclosed = top_level_lines(text)
    if unclosed:
        return [f"{path}:{len(text.splitlines())}: 有 code block 沒有關上"]
    raw = text.split("\n")
    problems = []
    headings = [(n, l) for n, l in lines if l.startswith("# ")]
    division = headings[0] if headings and headings[0][1].strip() == DIVISION_HEADING else None
    rules = headings[1:] if division else headings
    if not rules or not RULE_HEADING.match(rules[0][1]):
        problems.append(f"{path}:1: 第一個規則的標題不是「# Rule 1 - 規則名稱」")
    preamble = [n for n, l in lines if headings and n < headings[0][0] and l.strip()]
    if preamble:
        problems.append(f"{path}:{preamble[0]}: 第一個標題之前有別的內容")
    if division and len(rules) < 2:
        problems.append(f"{path}:{division[0]}: 只有一條規則，不寫「# 規則的分工」")
    elif division:
        problems += division_problems(path, raw, division[0], rules[0][0], len(rules))
    elif len(rules) >= 2:
        problems.append(f"{path}:1: 有兩條以上的規則，第一個「# Rule」之前要寫「# 規則的分工」和分工圖")
    bounds = [n for n, _ in rules] + [10**9]
    for index, (start, heading) in enumerate(rules):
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
            problems += example_problems(path, body, i, name[3:])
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
