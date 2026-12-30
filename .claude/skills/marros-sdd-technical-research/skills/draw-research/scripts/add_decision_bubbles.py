# /// script
# requires-python = ">=3.10"
# ///
"""替畫 research.html 的 Phase 2 Step 3，將 research.md 每個決定的全文放進網頁，滑到或點到標號、說明時以泡泡視窗顯示；再執行一次會換成最新的全文。"""
import argparse
import enum
import html
import re
import sys
from pathlib import Path

SECTION = re.compile(r"^## R(\d+)\. ([^\n]+)\n(.*?)(?=^## |\Z)", re.M | re.S)
ITEM = re.compile(r"^( *)(?:[-*]|(\d+)\.) +(.*)$")
START, END = "<!-- 泡泡視窗：由程式寫入，不手動修改 -->", "<!-- 泡泡視窗結束 -->"
WRITTEN = re.compile(rf"{re.escape(START)}.*?{re.escape(END)}\n?", re.S)
# research.md keeps the field names of spec-kit; the reader of the page sees them in Chinese.
LABELS = {"Decision": "決定", "Rationale": "理由", "Alternatives considered": "未採用的做法"}

STYLE = """
[data-decision]{cursor:help}
[data-decision]:not(.pin){border-radius:8px}
[data-decision]:hover,[data-decision].open{background-color:#8ab8ff1f;box-shadow:0 0 0 4px #8ab8ff1f}
.pin[data-decision]:hover,.pin[data-decision].open{background-color:#dbe8ff;box-shadow:0 0 0 4px #8ab8ff66}
[data-decision]:focus-visible{outline:2px solid #8ab8ff;outline-offset:3px}
.bubble{position:fixed;z-index:9;width:min(640px,calc(100vw - 24px));overflow:auto;color-scheme:dark;overscroll-behavior:contain;background:#2b3342;border:1px solid #8ab8ff;border-radius:10px;padding:14px 18px;box-shadow:0 10px 34px #000b;font-size:16px;line-height:1.6}
.bubble[hidden]{display:none}
.bubble h4{margin:0 0 6px;font-size:18px;color:#fff}
.bubble p{margin:0 0 8px;color:#e8e8e8}
.bubble ul,.bubble ol{list-style:disc;padding-left:22px;margin:0 0 4px}
.bubble ol{list-style:decimal}
.bubble li{display:list-item;margin:3px 0}
.bubble li strong{display:inline;line-height:inherit}
.bubble table{margin:8px 0;background:#222a37}
.bubble th,.bubble td{padding:6px 12px;font-size:15px}
.bubble code,.bubble pre{font-size:15px;color:#fff}
.bubble pre{overflow:auto;background:#222a37;padding:8px 12px;border-radius:6px}
"""

BEHAVIOUR = """
// The bubble shows the decision's own text from research.md, so the short notes on the picture never have to carry all of it.
{
  const bubble = document.createElement("div"); bubble.className = "bubble"; bubble.id = "bubble"; bubble.hidden = true; bubble.setAttribute("role", "tooltip"); document.body.append(bubble);
  let shown = null, held = false, timer = 0;
  const close = () => { clearTimeout(timer); shown?.classList.remove("open"); shown?.removeAttribute("aria-describedby"); shown = null; held = false; bubble.hidden = true; };
  const open = spot => {
    clearTimeout(timer);
    if (spot === shown) return;
    close(); shown = spot; spot.classList.add("open"); spot.setAttribute("aria-describedby", "bubble");
    bubble.replaceChildren(document.getElementById(`decision-${spot.dataset.decision}`).content.cloneNode(true));
    bubble.hidden = false; bubble.scrollTop = 0;
    // A long text scrolls inside the bubble: it takes the roomier side and never covers the note it explains.
    const at = spot.getBoundingClientRect(), gap = 10, below = innerHeight - at.bottom - 2 * gap, above = at.top - 2 * gap;
    bubble.style.maxHeight = "520px";
    const under = below >= bubble.offsetHeight || below >= above;
    bubble.style.maxHeight = `${Math.max(120, Math.min(520, under ? below : above))}px`;
    bubble.style.left = `${Math.max(12, Math.min(at.left, document.documentElement.clientWidth - bubble.offsetWidth - 12))}px`;
    bubble.style.top = `${under ? at.bottom + gap : at.top - gap - bubble.offsetHeight}px`;
  };
  const later = (act, wait) => { clearTimeout(timer); timer = setTimeout(act, wait); };
  for (const pin of document.querySelectorAll(".pin")) {
    const block = pin.closest("li, .group, td"), spot = block?.querySelectorAll(".pin").length === 1 ? block : pin;
    if (!document.getElementById(`decision-${pin.textContent.trim()}`)) continue;
    spot.dataset.decision = pin.textContent.trim(); spot.tabIndex = 0;
    spot.addEventListener("pointerenter", event => { if (event.pointerType === "mouse" && !held) later(() => open(spot), 120); });
    spot.addEventListener("pointerleave", event => { if (event.pointerType === "mouse" && !held) later(close, 250); });
    spot.addEventListener("click", () => { if (held && spot === shown) return close(); held = false; open(spot); held = true; });
    spot.addEventListener("keydown", event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); spot.click(); } });
  }
  // The pointer may move into the bubble to follow a link, scroll or copy text.
  bubble.addEventListener("pointerenter", () => clearTimeout(timer));
  bubble.addEventListener("pointerleave", event => { if (event.pointerType === "mouse" && !held) later(close, 250); });
  addEventListener("click", event => { if (!event.target.closest("[data-decision], .bubble")) close(); });
  addEventListener("keydown", event => { if (event.key === "Escape") close(); });
  addEventListener("scroll", event => { if (event.target === document) close(); }, true);
  addEventListener("resize", close);
}
"""


class ExitCode(enum.IntEnum):
    OK = 0
    FILE_UNREADABLE = 3
    DECISIONS_NOT_FOUND = 4


def inline(text: str) -> str:
    def link(match: re.Match[str]) -> str:
        target = match[2] if not match[2].startswith("#") else f"research.md{match[2]}"
        return f'<a href="{target.replace(chr(34), "%22")}">{match[1]}</a>'

    def words(part: str) -> str:
        part = re.sub(r"!?\[([^\]]*)\]\(([^)\s]+)\)", link, html.escape(part, quote=False))
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)

    return "".join(f"<code>{html.escape(part[1:-1], quote=False)}</code>" if re.fullmatch(r"`[^`]+`", part) else words(part) for part in re.split(r"(`[^`]+`)", text))


def table(lines: list[str]) -> str:
    def row(line: str, tag: str) -> str:
        cells = re.split(r"(?<!\\)\|", line.strip().removeprefix("|").removesuffix("|"))
        return "<tr>" + "".join(f"<{tag}>{inline(cell.strip().replace(chr(92) + '|', '|'))}</{tag}>" for cell in cells) + "</tr>"
    ruled = len(lines) > 1 and re.fullmatch(r"[\s|:-]+", lines[1])
    head, body = ([lines[0]], lines[2:]) if ruled else ([], lines)
    return "<table>" + "".join(f"<thead>{row(line, 'th')}</thead>" for line in head) + f"<tbody>{''.join(row(line, 'td') for line in body)}</tbody></table>"


def blocks(lines: list[str]) -> str:
    """Lists, tables, code and paragraphs; anything else is kept as a paragraph, so no line of the source goes missing."""
    out, at = [], 0

    def take(wanted) -> list[str]:
        nonlocal at
        first = at
        while at < len(lines) and wanted(lines[at]):
            at += 1
        return lines[first:at]

    while at < len(lines):
        line = lines[at]
        if not line.strip():
            at += 1
        elif line.lstrip().startswith("```"):
            at += 1
            code = take(lambda text: not text.lstrip().startswith("```"))
            at += 1
            out.append(f"<pre>{html.escape(chr(10).join(code), quote=False)}</pre>")
        elif item := ITEM.match(line):
            depth, kind, items = len(item[1]), "ol" if item[2] else "ul", []
            while at < len(lines) and (item := ITEM.match(lines[at])) and len(item[1]) == depth and bool(item[2]) == (kind == "ol"):
                at += 1
                inner = take(lambda text: not text.strip() or len(text) - len(text.lstrip()) > depth)
                margin = min((len(text) - len(text.lstrip()) for text in inner if text.strip()), default=0)
                items.append(f"<li>{inline(item[3])}{blocks([text[margin:] for text in inner])}</li>")
            out.append(f"<{kind}>{''.join(items)}</{kind}>")
        elif line.lstrip().startswith("|"):
            out.append(table(take(lambda text: text.lstrip().startswith("|"))))
        else:
            at += 1
            out.append(f"<p>{inline(line.strip().lstrip('#').strip())}</p>")
    return "".join(out)


def full_text(number: str, title: str, body: str) -> str:
    for name, shown in LABELS.items():
        body = re.sub(rf"^- \*\*{name}\*\*: ?", f"- **{shown}**：", body, flags=re.M)
    return f'<template id="decision-{number}"><h4>R{number}　{inline(title.strip())}</h4>{blocks(body.splitlines())}</template>'


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("page", type=Path, help="畫好的 research.html")
    parser.add_argument("research", type=Path, help="同一個資料夾的 research.md")
    args = parser.parse_args()

    try:
        page, research = args.page.read_text(encoding="utf-8"), args.research.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀不到檔案（{error}）", file=sys.stderr)
        return ExitCode.FILE_UNREADABLE

    decisions = SECTION.findall(research)
    if not decisions:
        print(f"{args.research}: 沒有任何一個決定；標題的格式是「## R1. 要決定什麼」", file=sys.stderr)
        return ExitCode.DECISIONS_NOT_FOUND

    written = "\n".join([START, f"<style>{STYLE}</style>", *(full_text(*decision) for decision in decisions), f"<script>{BEHAVIOUR}</script>", END, ""])
    page = WRITTEN.sub("", page)
    before, closing, after = page.rpartition("</body>")
    args.page.write_text(before + written + closing + after if closing else page + written, encoding="utf-8")
    print("、".join(f"R{number}" for number, *_ in decisions) + " 的全文已放入網頁")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
