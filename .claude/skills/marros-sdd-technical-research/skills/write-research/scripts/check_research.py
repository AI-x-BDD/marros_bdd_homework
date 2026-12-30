# /// script
# requires-python = ">=3.10"
# ///
"""替寫 research.md 的 Phase 1 Step 3，檢查總表與內文、連結、填位符號，規格的每一條需求是否都有決定，與技術草稿的每一條是否都有去處。"""
import argparse
import enum
import re
import sys
import urllib.parse
from pathlib import Path

ROW = re.compile(r"^\| \[R(\d+)\]\(#([^)]+)\) \| (.+?) \| (.+?) \|\s*$", re.M)
SECTION = re.compile(r"^## R(\d+)\. (.+)$", re.M)
HEADING = re.compile(r"^#{1,6} (.+)$", re.M)
FENCE = re.compile(r"^(`{3,})[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)
LINK = re.compile(r"\]\(([^)\s]+)\)")
DRAFT_ITEM = re.compile(r"^- \*\*([TQ]-\d{3})\*\*", re.M)
REQUIREMENT = re.compile(r"^- \*\*((?:FR|NFR)-\d{3})\*\*", re.M)
OWN_ITEM = re.compile(r"(?:FR|NFR)-\d{3}(?: 到 (?:FR|NFR)-\d{3})?")  # another spec's item carries the name of that spec
ITEM_RANGE = re.compile(r"\b([A-Z]+)-(\d{3}) 到 \1-(\d{3})")
PARTS = ("**對應的需求**", "**Decision**", "**Rationale**", "**Alternatives considered**")
DRAFT_SECTION = "## 技術草稿的核對"


class ExitCode(enum.IntEnum):
    OK = 0
    FILE_UNREADABLE = 3
    BAD_RESEARCH = 4


def anchor(heading: str) -> str:
    """The id Markdown viewers give a heading."""
    return re.sub(r"[^\w\- ]", "", heading.strip()).lower().replace(" ", "-")


def section_text(text: str, start: int) -> str:
    """From one heading up to the next one of the same level."""
    following = re.search(r"^## ", text[start + 1:], re.M)
    return text[start:start + 1 + following.start()] if following else text[start:]


def decision_problems(text: str) -> list[str]:
    """The table and the body must list the same decisions, in order, each with its three parts."""
    listed_numbers = [int(number) for number, *_ in ROW.findall(text)]
    numbers = [int(match.group(1)) for match in SECTION.finditer(text)]
    rows = {int(number): (target, title) for number, target, title, _ in ROW.findall(text)}
    sections = {int(match.group(1)): match for match in SECTION.finditer(text)}
    if not sections:
        return ["沒有任何一個決定；標題的格式是「## R1. 要決定什麼」"]
    found = []
    if numbers != list(range(1, len(numbers) + 1)):
        found.append(f"決定的編號未從 1 起連號：{'、'.join(f'R{number}' for number in numbers)}")
    if listed_numbers != numbers:
        found.append(f"總表的編號與內文不同：總表是 {'、'.join(f'R{number}' for number in listed_numbers)}，內文是 {'、'.join(f'R{number}' for number in numbers)}")
    for number, match in sections.items():
        title = match.group(2).strip()
        target, listed = rows.get(number, (None, None))
        if listed is not None and listed != title:
            found.append(f"R{number}: 總表寫「{listed}」，內文寫「{title}」")
        if target is not None and target != anchor(f"R{number}. {title}"):
            found.append(f"R{number}: 總表的連結對不到標題，應為 #{anchor(f'R{number}. {title}')}")
        body = section_text(text, match.start())
        found += [f"R{number}: 缺少 {part}" for part in PARTS if part not in body]
    return found


def link_problems(path: Path, text: str, written_later: set[str]) -> list[str]:
    """Every link must open, except to files that a later step of the skill writes."""
    found = []
    for link in LINK.findall(FENCE.sub("", text)):
        if re.match(r"^[a-z]+:", link):
            continue
        name, _, fragment = urllib.parse.unquote(link).partition("#")
        target = path.parent / name if name else path
        if not target.exists():
            if target.name in written_later:
                continue
            found.append(f"{path.name}: 連結的目標不存在 {link}")
        elif fragment and target.suffix == ".md":
            if fragment not in {anchor(heading) for heading in HEADING.findall(target.read_text(encoding="utf-8"))}:
                found.append(f"{path.name}: 連結的標題不存在 {link}")
    return found


def mentioned(text: str) -> set[str]:
    """Every numbered item the text names, the ones inside a range included."""
    found = set(re.findall(r"\b[A-Z]+-\d{3}", text))
    for kind, first, last in ITEM_RANGE.findall(text):
        found |= {f"{kind}-{number:03d}" for number in range(int(first), int(last) + 1)}
    return found


def requirement_problems(spec: str, text: str) -> list[str]:
    """Every requirement of the spec must be named in the decision that makes it work."""
    entries = [entry.strip() for line in text.splitlines() if line.startswith("- **對應的需求**: ") for entry in re.split("[、，,]", line.partition(": ")[2])]
    covered = mentioned("\n".join(entry for entry in entries if OWN_ITEM.fullmatch(entry)))
    return [f"規格的 {item} 沒有對應的決定" for item in dict.fromkeys(REQUIREMENT.findall(spec)) if item not in covered]


def draft_problems(draft: str, text: str) -> list[str]:
    """Every T and Q of the draft is either used here or said to belong elsewhere."""
    start = text.find(DRAFT_SECTION)
    if start < 0:
        return [f"專案有技術草稿，research.md 缺少「{DRAFT_SECTION[3:]}」"]
    handled = mentioned(section_text(text, start))
    items = DRAFT_ITEM.findall(draft)
    if not items:
        return ["技術草稿中找不到「- **T-001**」這種編號，無法核對"]
    return [f"技術草稿的 {item} 沒有去處" for item in items if item not in handled]


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("research", type=Path, help="寫好的 research.md")
    parser.add_argument("spec", type=Path, help="同一個資料夾的 spec.md")
    parser.add_argument("--techstack", type=Path, help="整個專案共用的 techstack.md；尚未建立時省略，連到它的連結就不檢查")
    parser.add_argument("--draft", type=Path, help="專案既有的技術草稿")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個不符合的地方")
    args = parser.parse_args()

    texts = {}
    for path in filter(None, (args.research, args.spec, args.techstack, args.draft)):
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            print(f"{path}: 讀不到檔案（{error}）", file=sys.stderr)
            return ExitCode.FILE_UNREADABLE

    # A project without techstack.md gets one only after the user has answered the questions.
    written_later = {"research.html"} if args.techstack else {"research.html", "techstack.md"}
    problems = decision_problems(texts[args.research]) + requirement_problems(texts[args.spec], texts[args.research])
    for path in filter(None, (args.research, args.techstack)):
        problems += [f"{path.name}: 留有填位符號 {mark}" for mark in re.findall(r"\{\{[^}]{0,20}", texts[path])]
        problems += link_problems(path, texts[path], written_later)
    if args.draft:
        problems += draft_problems(texts[args.draft], texts[args.research])
    for problem in problems[:args.max_problems]:
        print(problem)
    if len(problems) > args.max_problems:
        print(f"另有 {len(problems) - args.max_problems} 個未列出；需要時用 --max-problems 調高")
    return ExitCode.BAD_RESEARCH if problems else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
