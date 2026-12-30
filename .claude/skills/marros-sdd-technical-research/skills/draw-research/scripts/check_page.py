# /// script
# requires-python = ">=3.10"
# ///
"""替畫 research.html 的 Phase 2 Step 4，檢查每個決定都出現、都有全文、每條線都接得到，並以瀏覽器在幾種視窗寬度下檢查線與文字，再將整頁存成圖片。"""
import argparse
import enum
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DECISION = re.compile(r"^## R(\d+)\. ", re.M)
PIN = re.compile(r'<b class="pin[^"]*"[^>]*>(\d+)</b>')
NOTED_PIN = re.compile(r'<li>\s*<b class="pin[^"]*"[^>]*>(\d+)</b>')
SCRIPT = re.compile(r"<script>.*?</script>", re.S)
FULL_TEXT = re.compile(r'<template id="decision-(\d+)">.*?</template>', re.S)
READER_LINK = re.compile(r"<a\b[^>]*>")  # opened by the reader, not loaded by the page
EXTERNAL = re.compile(r"""(?:src|href)\s*=\s*["']https?:[^"']*|url\(\s*["']?https?:[^)"']*|@import[^;]*""")
BROWSER_NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge")
BROWSER_PATHS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
)
WIDTHS = (1920, 1440, 1280, 1000, 760)
PICTURE_WIDTH = 1440
TIMEOUT_SECONDS = 60
NO_MAP = "缺少 class 是 map 的區塊，線畫不出來"

# Goes in before the page's own script, which draws the lines: when it fails, there are no lines left to find fault with.
WATCH = """<script>window.pageErrors = []; addEventListener("error", event => pageErrors.push(event.message));</script>"""

# Runs inside the page: what a person would notice at a glance, measured.
PROBE = """
<script>
addEventListener("load", () => setTimeout(() => {
  const map = document.querySelector(".map"), zoom = +map.style.zoom || 1, frame = map.getBoundingClientRect(), cut = text => [...text.trim()].slice(0, 16).join("");
  const found = (window.pageErrors ?? []).map(message => `網頁的程式出錯：${message}`);
  const texts = [], walker = document.createTreeWalker(map, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (!node.data.trim() || node.parentElement.closest(".pin, script, style")) continue;
    const range = document.createRange(); range.selectNodeContents(node);
    for (const box of range.getClientRects()) texts.push([cut(node.data), box]);
  }
  const notes = [...map.querySelectorAll("[data-to]")].map(note => note.dataset.to);
  const lines = [...map.querySelectorAll(".wires path")].map((path, i) => {
    const points = [], length = path.getTotalLength();
    for (let at = 0; at <= length; at += 2) { const p = path.getPointAtLength(at); points.push([p.x * zoom + frame.x, p.y * zoom + frame.y]); }
    return [notes[i] ?? i, points];
  });
  if (lines.length !== notes.length) found.push(`要有 ${notes.length} 條線，只畫出 ${lines.length} 條`);
  for (const item of map.querySelectorAll(".side > li, .aside > li"))
    if (!item.querySelector("[data-to]")) found.push(`說明沒有接線「${cut(item.querySelector("strong")?.textContent ?? item.textContent)}」`);
  for (const pin of map.querySelectorAll(".picture > .pin:not([data-from])")) found.push(`圖上的標號 ${pin.textContent} 沒有接線`);
  for (const [name, points] of lines)
    for (const [text, box] of texts)
      if (points.some(([x, y]) => x > box.left - 3 && x < box.right + 3 && y > box.top + 2 && y < box.bottom - 2)) found.push(`線 ${name} 碰到文字「${text}」`);
  lines.forEach(([name, points], i) => lines.slice(i + 1).forEach(([other, others]) => {
    if (points.some(a => others.some(b => Math.hypot(a[0] - b[0], a[1] - b[1]) < 3))) found.push(`線 ${name} 與線 ${other} 交叉`);
  }));
  for (const pin of map.querySelectorAll(".picture > .pin")) {
    const a = pin.getBoundingClientRect();
    for (const [text, b] of texts) if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2) found.push(`標號 ${pin.textContent} 蓋住文字「${text}」`);
  }
  for (const node of document.querySelectorAll("main *"))
    if (!node.closest("svg, script, style") && getComputedStyle(node).display !== "inline" && node.scrollWidth > node.clientWidth + 1 && node.clientWidth) found.push(`內容超出範圍「${cut(node.textContent)}」`);
  const report = document.createElement("pre");
  report.id = "check-page"; report.textContent = JSON.stringify({ lines: lines.length, height: document.documentElement.scrollHeight, found: [...new Set(found)] });
  document.body.append(report);
}, 300));
</script>
"""


class ExitCode(enum.IntEnum):
    OK = 0
    FILE_UNREADABLE = 3
    BROWSER_NOT_FOUND = 4
    BAD_PAGE = 5
    BROWSER_FAILED = 6


def content_problems(page: str, research: str) -> list[str]:
    """What the text alone shows: missing decisions, loose lines, leftovers and outside resources."""
    page = SCRIPT.sub("", page)
    in_full = {int(number) for number in FULL_TEXT.findall(page)}
    page = FULL_TEXT.sub("", page)
    decisions = {int(number) for number in DECISION.findall(research)}
    explained, shown = {int(n) for n in NOTED_PIN.findall(page)}, {int(n) for n in PIN.findall(page)}
    starts, ends = re.findall(r'data-from="([^"]+)"', page), re.findall(r'data-to="([^"]+)"', page)
    found = [f"R{number} 沒有出現在網頁的任何一段說明" for number in sorted(decisions - explained)]
    found += [f"R{number} 沒有放入全文" for number in sorted(decisions - in_full)]
    found += [f"網頁有標號 {number}，research.md 沒有 R{number}" for number in sorted(shown - decisions)]
    found += [f"線的代號重複：{key}" for key in sorted({k for k in starts if starts.count(k) > 1} | {k for k in ends if ends.count(k) > 1})]
    found += [f"線只有一端：{key}" for key in sorted(set(starts) ^ set(ends))]
    found += [f"留有填位符號 {mark}" for mark in re.findall(r"\{\{[^}]{0,20}", page)]
    found += [f"從網路載入 {target}" for target in EXTERNAL.findall(READER_LINK.sub("", page))]
    if not re.search(r'class="map"', page):
        found.append(NO_MAP)
    return found


def find_browser(given: str | None) -> str | None:
    if given:
        return given if Path(given).is_file() else shutil.which(given)
    return next((path for path in map(shutil.which, BROWSER_NAMES) if path), None) or next((path for path in BROWSER_PATHS if Path(path).is_file()), None)


def run_browser(browser: str, folder: Path, size: tuple[int, int], *options: str) -> str:
    command = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={folder / 'profile'}",
               f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=3000", *options, (folder / "page.html").as_uri()]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS).stdout


def measure(browser: str, folder: Path, width: int) -> dict | None:
    """The probe's report at one window width; None when the page never finished."""
    match = re.search(r'<pre id="check-page">(.*?)</pre>', run_browser(browser, folder, (width, 2000), "--dump-dom"), re.S)
    return json.loads(html.unescape(match.group(1))) if match else None


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("page", type=Path, help="畫好的 research.html")
    parser.add_argument("research", type=Path, help="同一個資料夾的 research.md")
    parser.add_argument("picture", type=Path, help="整頁的圖片要存到哪裡，副檔名是 .png")
    parser.add_argument("--browser", help="Chrome、Edge 或 Chromium 的執行檔；省略時自行尋找")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個不符合的地方")
    args = parser.parse_args()

    try:
        page, research = args.page.read_text(encoding="utf-8"), args.research.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"讀不到檔案（{error}）", file=sys.stderr)
        return ExitCode.FILE_UNREADABLE

    problems, failure = content_problems(page, research), None
    browser = find_browser(args.browser)
    if browser is None:
        print("這台電腦找不到 Chrome、Edge 或 Chromium，線與文字未檢查", file=sys.stderr)
        failure = ExitCode.BROWSER_NOT_FOUND
    elif not any(problem == NO_MAP or problem.startswith("線只有一端") for problem in problems):  # the page's script needs them
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
            folder = Path(name)
            probed = re.sub(r"<head[^>]*>", lambda head: head.group(0) + WATCH, page, count=1)
            (folder / "page.html").write_text(probed.replace("</body>", PROBE + "</body>") if "</body>" in page else probed + PROBE, encoding="utf-8")
            try:
                reports = {width: measure(browser, folder, width) for width in WIDTHS}
                if None in reports.values():
                    raise RuntimeError("網頁的程式沒有跑完")
                for width, report in reports.items():
                    problems += [f"視窗寬 {width}：{problem}" for problem in report["found"]]
                (folder / "page.html").write_text(page, encoding="utf-8")
                args.picture.parent.mkdir(parents=True, exist_ok=True)
                args.picture.unlink(missing_ok=True)  # a picture left from an earlier run must not pass for this one
                run_browser(browser, folder, (PICTURE_WIDTH, reports[PICTURE_WIDTH]["height"]), f"--screenshot={args.picture.resolve()}")
                if not args.picture.is_file():
                    raise RuntimeError("圖片沒有存下來")
                print(f"整頁的圖片：{args.picture}")
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
                print(f"{browser}: 無法檢查這一頁（{error}）", file=sys.stderr)
                failure = ExitCode.BROWSER_FAILED

    for problem in problems[:args.max_problems]:
        print(problem)
    if len(problems) > args.max_problems:
        print(f"另有 {len(problems) - args.max_problems} 個未列出；需要時用 --max-problems 調高")
    return ExitCode.BAD_PAGE if problems else failure or ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
