# /// script
# requires-python = ">=3.10"
# ///
"""替畫 research.html 的 Phase 2 Step 2，將決定依照出現在網頁上的先後重新編號，research.html、research.md 與連到它的 techstack.md 一起改。"""
import argparse
import enum
import re
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

SECTION = re.compile(r"^## R(\d+)\. ", re.M)
ROW = re.compile(r"^\| \[R(\d+)\]\(#[^\n]*\n", re.M)
PIN = re.compile(r'(<b class="pin[^"]*"[^>]*>)(\d+)(</b>)')
LEGEND = re.compile(r"(?<!\d)(\d+) 就是 R\1\b")
MARKDOWN_ANCHOR = re.compile(r"\]\(([^)#\s]*)#r(\d+)-")
PAGE_ANCHOR = re.compile(r'(href="research\.md#r)(\d+)-')
# Code, addresses and names such as "Cloudflare R2" or another spec's "的 R2" are not decisions of this file.
MENTION = re.compile(r"`[^`\n]*`|https?://[^\s)\"<]+|(?<![A-Za-z0-9#-])(?<![A-Za-z] )(?<!的 )R\d+(?:(?:、| 到 )R\d+)*(?![A-Za-z0-9])")
SCRIPT = re.compile(r"<(script|style)>.*?</\1>", re.S)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class ExitCode(enum.IntEnum):
    OK = 0
    FILE_UNREADABLE = 3
    DECISIONS_DIFFER = 4


class ReadingOrder(HTMLParser):
    """Collects pin numbers as a reader meets them: down the page, and by height inside a picture."""

    def __init__(self) -> None:
        super().__init__()
        self.numbers: list[int] = []
        self.path: list[tuple[str, set[str]]] = []
        self.in_map = False
        self.around: int | None = None  # depth of the block that holds a picture with notes at both sides
        self.placed: list[tuple[float, float, int]] = []
        self.beside: list[int] = []
        self.pin: tuple[float, float] | None | bool = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in VOID:
            return
        given = dict(attrs)
        classes = set((given.get("class") or "").split())
        self.in_map = self.in_map or "map" in classes
        if "around" in classes:
            self.around = len(self.path)
        if tag == "b" and "pin" in classes and self.in_map:
            spot = [re.search(rf"\b{side}:\s*([\d.]+)%", given.get("style") or "") for side in ("top", "left")]
            self.pin = (float(spot[0][1]), float(spot[1][1])) if all(spot) else None
        self.path.append((tag, classes))

    def handle_data(self, data: str) -> None:
        if self.pin is False or not data.strip().isdigit():
            return
        number = int(data)
        if self.around is None:
            self.numbers.append(number)
        elif self.pin:
            self.placed.append((*self.pin, number))
        else:
            self.beside.append(number)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID or not any(name == tag for name, _ in self.path):
            return
        while self.path.pop()[0] != tag:
            pass
        if tag == "b":
            self.pin = False
        if self.around is not None and len(self.path) <= self.around:
            self.numbers += [number for *_, number in sorted(self.placed)] + self.beside
            self.placed, self.beside, self.around = [], [], None


def new_numbers(page: str) -> dict[int, int]:
    """Old number to new number, by first appearance."""
    order = ReadingOrder()
    order.feed(SCRIPT.sub("", page))
    return {old: new for new, old in enumerate(dict.fromkeys(order.numbers), 1)}


def renumber_mentions(text: str, numbers: dict[int, int]) -> str:
    def replace(match: re.Match[str]) -> str:
        found = match.group(0)
        if not found.startswith("R"):
            return found
        old: list[int] = []
        for joint, number in re.findall(r"(、| 到 |^)R(\d+)", found):
            old += range(old[-1] + 1, int(number) + 1) if joint == " 到 " else [int(number)]
        if not set(old) <= set(numbers):
            return found
        return "、".join(f"R{number}" for number in sorted(numbers[number] for number in old))
    return MENTION.sub(replace, text)


def renumber_page(page: str, numbers: dict[int, int]) -> str:
    fixed = [match.span() for match in SCRIPT.finditer(page)]
    parts, at = [], 0
    for start, end in [*fixed, (len(page), len(page))]:
        text = LEGEND.sub(lambda m: f"{numbers.get(int(m[1]), int(m[1]))} 就是 R{m[1]}", page[at:start])
        text = PIN.sub(lambda m: f"{m[1]}{numbers.get(int(m[2]), int(m[2]))}{m[3]}", text)
        text = PAGE_ANCHOR.sub(lambda m: f"{m[1]}{numbers.get(int(m[2]), int(m[2]))}-", text)
        parts += [renumber_mentions(text, numbers), page[start:end]]
        at = end
    return "".join(parts)


def renumber_anchors(text: str, path: Path, research: Path, numbers: dict[int, int]) -> str:
    """Only links that open this research.md; another spec's file has numbers of its own."""
    def replace(match: re.Match[str]) -> str:
        target = path.parent / urllib.parse.unquote(match[1]) if match[1] else path
        return f"]({match[1]}#r{numbers.get(int(match[2]), int(match[2]))}-" if target.resolve() == research.resolve() else match.group(0)
    return MARKDOWN_ANCHOR.sub(replace, text)


def sort_blocks(text: str, spans: list[tuple[int, int, int]], numbers: dict[int, int]) -> str:
    """Puts neighbouring blocks, given as (old number, start, end), in the order of their new numbers."""
    ordered = sorted(spans, key=lambda span: numbers[span[0]])
    return text[:spans[0][1]] + "".join(text[start:end] for _, start, end in ordered) + text[spans[-1][2]:]


def renumber_research(text: str, path: Path, numbers: dict[int, int]) -> str:
    rows = [(int(match[1]), *match.span()) for match in ROW.finditer(text)]
    if rows:
        text = sort_blocks(text, rows, numbers)
    heads = [match.start() for match in re.finditer(r"^## ", text, re.M)] + [len(text)]
    sections = [(int(match[1]), match.start(), heads[heads.index(match.start()) + 1]) for match in SECTION.finditer(text)]
    text = sort_blocks(text, sections, numbers)
    return renumber_mentions(renumber_anchors(text, path, path, numbers), numbers)


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("page", type=Path, help="畫好的 research.html")
    parser.add_argument("research", type=Path, help="同一個資料夾的 research.md")
    parser.add_argument("--techstack", type=Path, help="整個專案共用的 techstack.md；尚未建立時省略")
    args = parser.parse_args()

    texts = {}
    for path in filter(None, (args.page, args.research, args.techstack)):
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            print(f"{path}: 讀不到檔案（{error}）", file=sys.stderr)
            return ExitCode.FILE_UNREADABLE

    numbers, decisions = new_numbers(texts[args.page]), {int(number) for number in SECTION.findall(texts[args.research])}
    if set(numbers) != decisions:
        for number in sorted(decisions - set(numbers)):
            print(f"R{number} 沒有出現在網頁上，編號未改", file=sys.stderr)
        for number in sorted(set(numbers) - decisions):
            print(f"網頁有標號 {number}，research.md 沒有 R{number}，編號未改", file=sys.stderr)
        return ExitCode.DECISIONS_DIFFER

    changed = {old: new for old, new in sorted(numbers.items()) if old != new}
    if changed:
        args.page.write_text(renumber_page(texts[args.page], numbers), encoding="utf-8")
        args.research.write_text(renumber_research(texts[args.research], args.research, numbers), encoding="utf-8")
        if args.techstack:
            args.techstack.write_text(renumber_anchors(texts[args.techstack], args.techstack, args.research, numbers), encoding="utf-8")
    print("\n".join(f"R{old} 改成 R{new}" for old, new in changed.items()) or "編號已經依照先後排列")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
