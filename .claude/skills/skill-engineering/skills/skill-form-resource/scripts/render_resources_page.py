# /// script
# requires-python = ">=3.10"
# ///
"""替寫決定紀錄的 Phase 1 Step 4，從 skill 的 resources/ 產生網站上的第二級網頁，並列出決定點名了卻不存在的檔案。"""
import argparse
import enum
import html
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


class ExitCode(enum.IntEnum):
    OK = 0
    SKILL_NOT_FOUND = 3
    NO_RESOURCES = 4
    FORMAT_ERROR = 5
    MISSING_TARGET = 6
    NOT_REGISTERED = 7
    UNSAFE_PATH = 8


# The field shown under an item's title in the listing, first one present wins.
SUBTITLE_FIELDS = ("收", "狀態", "落在")
ITEM_ID = re.compile(r"^([A-Z]+-[A-Z]?\d+)\s+(.+)$")
FIELD = re.compile(r"^- ([^：\s][^：]*)：(.*)$")
SUB_BULLET = re.compile(r"^  - (.+)$")
# Paths inside the skill that a field may name; tier-1 paths are repo-relative and not checked.
SKILL_PATH = re.compile(r"`((?:rules|templates|scripts|sops|skills|resources|memo)/[^`\s]+|SKILL\.md)`")


@dataclass
class Field:
    name: str
    text: str
    items: list[str] = field(default_factory=list)


@dataclass
class Item:
    item_id: str | None
    title: str
    fields: list[Field] = field(default_factory=list)


@dataclass
class Group:
    title: str
    intro: list[str] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)


@dataclass
class Resource:
    title: str
    intro: list[str] = field(default_factory=list)
    groups: list[Group] = field(default_factory=list)


class FormatError(Exception):
    pass


def parse_resource(path: Path) -> Resource:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("# "):
        raise FormatError(f"{path.name} 第 1 行：要是「# 標題」")
    resource = Resource(lines[0][2:].strip())
    group: Group | None = None
    item: Item | None = None
    for number, line in enumerate(lines[1:], start=2):
        where = f"{path.name} 第 {number} 行"
        if not line.strip() or line.startswith(">"):
            continue
        if line.startswith("## "):
            group, item = Group(line[3:].strip()), None
            resource.groups.append(group)
        elif line.startswith("### "):
            if group is None:
                raise FormatError(f"{where}：### 要放在 ## 底下")
            heading = line[4:].strip()
            matched = ITEM_ID.match(heading)
            item = Item(matched[1], matched[2]) if matched else Item(None, heading)
            group.items.append(item)
        elif (matched := FIELD.match(line)) and item is not None:
            item.fields.append(Field(matched[1].strip(), matched[2].strip()))
        elif (matched := SUB_BULLET.match(line)) and item is not None and item.fields:
            item.fields[-1].items.append(matched[1].strip())
        elif item is None and not line.startswith(("-", " ", "#")):
            (group.intro if group else resource.intro).append(line.strip())
        else:
            raise FormatError(f"{where}：看不懂這一行，項目底下只能有「- 欄位：值」和縮兩格的「  - 子項」")
    return resource


def inline(text: str) -> str:
    """Escape first, then turn `code`, **bold** and [text](http…) into tags."""
    out = html.escape(text, quote=True)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)


def paragraphs(lines: list[str]) -> str:
    return "".join(f"<p>{inline(line)}</p>" for line in lines)


def missing_targets(skill_dir: Path, resources: dict[str, Resource]) -> list[str]:
    root = skill_dir.resolve()
    missing = []
    for name, resource in resources.items():
        for group in resource.groups:
            for item in group.items:
                for fld in item.fields:
                    for text in [fld.text, *fld.items]:
                        for rel in SKILL_PATH.findall(text):
                            target = (root / rel).resolve()
                            if not target.is_relative_to(root) or not target.exists():
                                label = item.item_id or item.title
                                missing.append(f"{name}〈{label}〉的「{fld.name}」：{rel}")
    return missing


def render(skill_name: str, source: str, resources: dict[str, Resource]) -> str:
    def note_id(part: int, grp: int, idx: int, item: Item) -> str:
        return f"note-{item.item_id.lower()}" if item.item_id else f"note-{part}-{grp}-{idx}"

    out = [
        "<!doctype html>",
        '<html lang="zh-Hant">',
        "<head>",
        '  <meta charset="utf-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1">',
        f"  <title>{html.escape(skill_name)} 的第二級知識</title>",
        '  <link rel="stylesheet" href="assets/style.css">',
        f"  <!-- 由 render_resources_page.py 從 {html.escape(source)}/resources/ 產生，不要手改 -->",
        "</head>",
        f'<body data-page="skill-{html.escape(skill_name)}">',
        "<main>",
        '  <template data-for="overview">',
        "    <h2>本篇重點</h2>",
        f'    <p class="lead">這一頁記 <code>{html.escape(skill_name)}</code> 的第二級知識：打造它時依據的決定、理由和來源。第一級是網站的摘要；第二級是和需求方討論過、精煉成 skill 的決定。</p>',
        '    <div class="callout">',
        "      <strong>依據</strong>",
        f"      <p>由 <code>{html.escape(source)}/resources/</code> 產生，不要手改：改了 resources/，就重新產生這一頁。skill 執行時不讀 resources/。</p>",
        "    </div>",
        "    <ul>",
    ]
    for resource in resources.values():
        out.append(f"      <li><strong>{inline(resource.title)}</strong>：{inline(resource.intro[0] if resource.intro else '')}</li>")
    out += ["    </ul>", "  </template>"]
    for part, resource in enumerate(resources.values(), start=1):
        out += [
            "",
            f'  <section class="part" id="part-{part}">',
            f"    <h2>{inline(resource.title)}</h2>",
            f'    <div class="intro">{paragraphs(resource.intro)}</div>',
        ]
        for grp, group in enumerate(resource.groups, start=1):
            out += [f'    <section class="chart" id="part-{part}-{grp}">', f"      <h3>{inline(group.title)}</h3>"]
            if group.intro:
                out.append(f'      <div class="intro">{paragraphs(group.intro)}</div>')
            out.append('      <ol class="listing listing--items">')
            for idx, item in enumerate(group.items, start=1):
                sub = next((f for name in SUBTITLE_FIELDS for f in item.fields if f.name == name), None)
                parts = [f'<span class="item-id">{html.escape(item.item_id)}</span>' if item.item_id else "",
                         f'<span class="item-title">{inline(item.title)}</span>',
                         f'<span class="item-sub">{inline(sub.name)}：{inline(sub.text or "、".join(sub.items))}</span>' if sub else ""]
                out.append(f'        <li><button type="button" data-note="{note_id(part, grp, idx, item)}">{"".join(parts)}</button></li>')
            out.append("      </ol>")
            for idx, item in enumerate(group.items, start=1):
                heading = f"{item.item_id} {item.title}" if item.item_id else item.title
                out += [f'      <template data-for="{note_id(part, grp, idx, item)}">', f"        <h2>{inline(heading)}</h2>", '        <dl class="fields">']
                for fld in item.fields:
                    body = inline(fld.text)
                    if fld.items:
                        body += "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in fld.items) + "</ul>"
                    out.append(f"          <dt>{inline(fld.name)}</dt><dd>{body}</dd>")
                out += ["        </dl>", "      </template>"]
            out.append("    </section>")
        out.append("  </section>")
    out += ["</main>", '<script src="assets/course.js"></script>', '<script src="assets/site.js"></script>', "</body>", "</html>", ""]
    return "\n".join(out)


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("skill_dir", type=Path, help="skill 的資料夾，底下要有 resources/*.md")
    parser.add_argument("--site", type=Path, required=True, help="放第二級網頁的網站資料夾；網頁寫成它底下的 skill-<skill 名稱>.html")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個點名了卻不存在的檔案")
    args = parser.parse_args()

    skill_dir = args.skill_dir.resolve()
    if not (skill_dir / "SKILL.md").is_file():
        print(f"{args.skill_dir}: 找不到 SKILL.md", file=sys.stderr)
        return ExitCode.SKILL_NOT_FOUND
    resources_dir = skill_dir / "resources"
    paths = sorted(resources_dir.glob("*.md"))
    if not paths:
        print(f"{resources_dir}: 沒有 .md 檔", file=sys.stderr)
        return ExitCode.NO_RESOURCES
    for path in paths:
        if path.resolve().parent != resources_dir.resolve():
            print(f"{path}: 指到 resources/ 以外的檔案", file=sys.stderr)
            return ExitCode.UNSAFE_PATH
    try:
        resources = {p.name: parse_resource(p) for p in paths}
    except FormatError as error:
        print(error, file=sys.stderr)
        return ExitCode.FORMAT_ERROR

    missing = missing_targets(skill_dir, resources)
    if missing:
        print("點名了卻不存在的檔案：", file=sys.stderr)
        for line in missing[: args.max_problems]:
            print(f"  {line}", file=sys.stderr)
        if len(missing) > args.max_problems:
            print(f"另有 {len(missing) - args.max_problems} 個沒列出；需要時用 --max-problems 調高", file=sys.stderr)
        return ExitCode.MISSING_TARGET

    page_file = f"skill-{skill_dir.name}.html"
    course = args.site / "assets" / "course.js"
    if not course.is_file() or f"page: '{page_file}'" not in course.read_text(encoding="utf-8"):
        print(f"{course}: 還沒登記這一頁，在 pages 加上：", file=sys.stderr)
        print(f"    {{ id: 'skill-{skill_dir.name}', title: '{skill_dir.name}', page: '{page_file}', shelf: 'skills' }},", file=sys.stderr)
        return ExitCode.NOT_REGISTERED

    output = args.site / page_file
    # Shown on the page as where to edit; relative to the folder holding the site, which is the repo here.
    try:
        source = Path(os.path.relpath(skill_dir, args.site.resolve().parent)).as_posix()
    except ValueError:  # on another drive, Windows has no relative path
        source = skill_dir.name
    output.write_text(render(skill_dir.name, source, resources), encoding="utf-8")
    count = sum(len(g.items) for r in resources.values() for g in r.groups)
    print(f"{output}：{len(resources)} 份 resources、{count} 項")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
