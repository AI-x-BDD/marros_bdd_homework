# /// script
# requires-python = ">=3.10"
# ///
"""替建立或優化 skill 時寫好改動方案的下一步，把方案「改好之後的 SOP」裡的每份 SOP，或直接傳入的 SKILL.md、sops/ 底下的 SOP 檔，畫成 Mermaid 流程圖寫進圖檔；stdout 只交回圖檔路徑和每份 SOP 的數目，圖不經過呼叫它的 AI。"""
import argparse
import enum
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

PLAN_SECTION = "## 改好之後的 SOP"
FENCE_OPEN = re.compile(r"^(`{3,})(.*)$")
PHASE = re.compile(r"^## Phase (\d+) -- (.+)$")
STEP = re.compile(r"^(\d+)\. (.+)$")
CASE = re.compile(r"^[ \t]+- 如果(?P<cond>.+?)，就(?P<result>.+)。(?P<mark>（(?:新增|改寫)，問題[^）]*）)?$")
MARK = re.compile(r"（(新增|改寫)，問題[^）]*）")
BACK = re.compile(r"回到 Phase (\d+) Step (\d+)")
NAMED_BACK = re.compile(r"回到點名那份.+?的步驟")
END_PHRASES = ("到此結束", "不往下做")
MAX_WIDTH = 40
TRAILING = set("，。、；：）」』？！")
ESCAPES = str.maketrans({"#": "#35;", '"': "#34;", "`": "#96;", "<": "#60;", ">": "#62;", "&": "#38;", "|": "#124;"})
MARK_CLASS = {"新增": "added", "改寫": "rewritten"}


class ExitCode(enum.IntEnum):
    OK = 0
    SOURCE_UNREADABLE = 3
    UNDRAWABLE = 4
    OUTPUT_UNWRITABLE = 5


@dataclass
class Case:
    line_no: int
    condition: str
    result: str
    mark: str
    kind: str  # back | named | end | action
    target: tuple[int, int] | None = None
    extra: bool = False


@dataclass
class Step:
    number: int
    text: str
    line_no: int
    cases: list[Case] = field(default_factory=list)


@dataclass
class Phase:
    number: int
    title: str
    line_no: int
    narrative: str | None = None
    steps: list[Step] = field(default_factory=list)


@dataclass
class Sop:
    name: str
    phases: list[Phase] = field(default_factory=list)
    entry_table: bool = False


class Problems:
    """Undrawable lines, kept sortable by input file and line number."""

    def __init__(self) -> None:
        self.items: list[tuple[int, int, str]] = []

    def add(self, source: int, line_no: int, message: str) -> None:
        self.items.append((source, line_no, message))

    def at(self, source: int, name: str, line_no: int, reason: str, text: str) -> None:
        self.add(source, line_no, f"{name} 第 {line_no} 行：{reason}：{text.strip()}")


def fence_closer(marker: str) -> re.Pattern[str]:
    return re.compile(r"^`{%d,}\s*$" % len(marker))


def is_sop_file(path: Path) -> bool:
    return path.name == "SKILL.md" or path.parent.name == "sops"


def sop_file_name(path: Path) -> str:
    resolved = path.resolve()
    if resolved.name == "SKILL.md":
        return f"{resolved.parent.name}/SKILL.md"
    return f"{resolved.parent.parent.name}/sops/{resolved.name}"


def blocks_from_plan(path: Path, lines: list[str], source: int, problems: Problems) -> list[tuple[str, list[tuple[int, str]]]]:
    """Each fenced block under the plan's 「改好之後的 SOP」 section, named by the ### heading before it."""
    start, closer = None, None
    for index, line in enumerate(lines):
        if closer:
            if closer.match(line):
                closer = None
            continue
        opened = FENCE_OPEN.match(line)
        if opened:
            closer = fence_closer(opened.group(1))
        elif line.startswith(PLAN_SECTION):
            start = index
            break
    if start is None:
        problems.add(source, 0, f"{path.name}：找不到「{PLAN_SECTION}」段落")
        return []

    blocks: list[tuple[str, list[tuple[int, str]]]] = []
    title, title_line, unclosed = None, 0, False
    index = start + 1
    while index < len(lines):
        line = lines[index]
        opened = FENCE_OPEN.match(line)
        if opened:
            closing = fence_closer(opened.group(1))
            end = index + 1
            while end < len(lines) and not closing.match(lines[end]):
                end += 1
            if end >= len(lines):
                problems.at(source, path.name, index + 1, "SOP 區塊沒有收尾的圍欄", line)
                unclosed = True
                break
            name = title or f"改好之後的 SOP 第 {len(blocks) + 1} 個區塊"
            blocks.append((name, [(number + 1, lines[number]) for number in range(index + 1, end)]))
            title = None
            index = end + 1
            continue
        if line.startswith("## ") or line.startswith("# "):
            break
        if line.startswith("### "):
            if title is not None:
                problems.at(source, path.name, title_line, "標題底下沒有 SOP 區塊", lines[title_line - 1])
            title, title_line = line[4:].replace("`", "").strip(), index + 1
        elif line.strip():
            problems.at(source, path.name, index + 1, "SOP 區塊以外的文字", line)
        index += 1
    if title is not None:
        problems.at(source, path.name, title_line, "標題底下沒有 SOP 區塊", lines[title_line - 1])
    if not blocks and not unclosed:
        problems.add(source, start + 1, f"{path.name} 第 {start + 1} 行：段落裡沒有 SOP 區塊")
    return blocks


def sop_region(numbered: list[tuple[int, str]]) -> tuple[list[tuple[int, str]], bool]:
    """Lines to draw, and whether the text is only an entry table."""
    rest = numbered
    non_empty = [i for i, (_, text) in enumerate(rest) if text.strip()]
    if non_empty and rest[non_empty[0]][1].strip() == "---":
        after = next((i for i in range(non_empty[0] + 1, len(rest)) if rest[i][1].strip() == "---"), None)
        if after is not None:
            rest = rest[after + 1 :]
    closer, sop_start, has_entry = None, None, False
    headings: list[int] = []
    for i, (_, text) in enumerate(rest):
        if closer:
            if closer.match(text):
                closer = None
            continue
        opened = FENCE_OPEN.match(text)
        if opened:
            closer = fence_closer(opened.group(1))
            continue
        if text.startswith("# "):
            headings.append(i)
            if text.strip() == "# SOP" and sop_start is None:
                sop_start = i
            elif text.strip() == "# 入口":
                has_entry = True
    if sop_start is not None:
        stop = next((h for h in headings if h > sop_start), len(rest))
        return rest[sop_start + 1 : stop], False
    if has_entry:
        return [], True
    return rest, False


def parse_sop(name: str, numbered: list[tuple[int, str]], source: int, problems: Problems) -> Sop:
    region, entry_table = sop_region(numbered)
    sop = Sop(name=name, entry_table=entry_table)
    if entry_table:
        return sop
    found = Problems()
    phase: Phase | None = None
    for line_no, text in region:
        if not text.strip():
            continue
        if matched := PHASE.match(text):
            phase = Phase(int(matched.group(1)), matched.group(2).strip(), line_no)
            sop.phases.append(phase)
        elif matched := STEP.match(text):
            if phase is None:
                found.at(source, name, line_no, "在 Phase 標題之前的步驟", text)
            else:
                phase.steps.append(Step(int(matched.group(1)), matched.group(2).strip(), line_no))
        elif matched := CASE.match(text):
            if phase is None or not phase.steps:
                found.at(source, name, line_no, "不在步驟底下的子情境", text)
                continue
            case = classify_case(matched, line_no)
            if case is None:
                found.at(source, name, line_no, "認不出回到哪一步，要寫成回到 Phase X Step Y", text)
            elif case == "many":
                found.at(source, name, line_no, "一行子情境有兩個以上的回頭", text)
            else:
                phase.steps[-1].cases.append(case)
        elif phase is not None and not phase.steps and phase.narrative is None:
            phase.narrative = text.strip()
        else:
            found.at(source, name, line_no, "認不出的行", text)

    if not sop.phases or not any(p.steps for p in sop.phases):
        first = numbered[0][0] if numbered else 0
        problems.add(source, first, f"{name}：整份認不出 Phase 或步驟")
        return sop
    problems.items += found.items
    check_numbers(sop, source, problems)
    return sop


def classify_case(matched: re.Match[str], line_no: int) -> Case | str | None:
    condition, result, mark = matched.group("cond").strip(), matched.group("result").strip(), matched.group("mark") or ""
    backs = BACK.findall(result)
    if len(backs) > 1:
        return "many"
    if backs:
        target = (int(backs[0][0]), int(backs[0][1]))
        bare = f"回到 Phase {target[0]} Step {target[1]}"
        return Case(line_no, condition, result, mark, "back", target, result != bare)
    if named := NAMED_BACK.search(result):
        return Case(line_no, condition, result, mark, "named", extra=result != named.group(0))
    if "回到" in result:
        return None
    kind = "end" if any(phrase in result for phrase in END_PHRASES) else "action"
    return Case(line_no, condition, result, mark, kind)


def check_numbers(sop: Sop, source: int, problems: Problems) -> None:
    seen_phases: set[int] = set()
    steps: set[tuple[int, int]] = set()
    for phase in sop.phases:
        if phase.number in seen_phases:
            problems.add(source, phase.line_no, f"{sop.name} 第 {phase.line_no} 行：重複的 Phase 編號：Phase {phase.number}")
        seen_phases.add(phase.number)
        if not phase.steps:
            problems.add(source, phase.line_no, f"{sop.name} 第 {phase.line_no} 行：Phase {phase.number} 底下沒有步驟")
        numbers: set[int] = set()
        for step in phase.steps:
            if step.number in numbers:
                problems.add(source, step.line_no, f"{sop.name} 第 {step.line_no} 行：重複的步驟編號：Step {step.number}")
            numbers.add(step.number)
            steps.add((phase.number, step.number))
    for phase in sop.phases:
        for step in phase.steps:
            for case in step.cases:
                if case.kind == "back" and case.target not in steps:
                    problems.add(
                        source,
                        case.line_no,
                        f"{sop.name} 第 {case.line_no} 行：回到的 Phase {case.target[0]} Step {case.target[1]} 不存在：如果{case.condition}，就{case.result}。",
                    )


def width(token: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in token)


def tokens(text: str) -> list[str]:
    found: list[str] = []
    for piece in re.findall(r"`[^`]*`|[A-Za-z0-9]+|.", text):
        if found and piece in TRAILING:
            found[-1] += piece
        else:
            found.append(piece)
    return found


def wrap(text: str) -> list[str]:
    lines: list[str] = []
    current = ""
    for token in tokens(text):
        if current and width(current) + width(token) > MAX_WIDTH:
            lines.append(current.rstrip())
            current = ""
        if not current and not token.strip():
            continue
        current += token
    if current.strip():
        lines.append(current.rstrip())
    return lines or [""]


def label(*parts: str) -> str:
    """Wrap each part, escape each line, then join with <br/> so the breaks themselves stay unescaped."""
    return "<br/>".join(line.translate(ESCAPES) for part in parts if part for line in wrap(part))


def mark_class(text: str) -> str | None:
    matched = MARK.search(text)
    return MARK_CLASS[matched.group(1)] if matched else None


def draw(sop: Sop) -> tuple[str, int, int]:
    """Mermaid flowchart text, plus the step nodes and sub-case edges counted from what was drawn."""
    order = [(phase, step) for phase in sop.phases for step in phase.steps]
    node_id = {(phase.number, step.number): f"P{phase.number}S{step.number}" for phase, step in order}
    ids = [node_id[(phase.number, step.number)] for phase, step in order]
    following = dict(zip(ids, ids[1:] + ["DONE"]))

    declared: set[str] = {"DONE"}
    classes: dict[str, list[str]] = {"added": [], "rewritten": []}
    body = ['%%{init: {"flowchart": {"wrappingWidth": 400}}}%%', "flowchart TD"]
    uses_named = False
    for phase in sop.phases:
        body.append(f'  subgraph P{phase.number}["{label(f"Phase {phase.number} -- {phase.title}", phase.narrative or "")}"]')
        for step in phase.steps:
            sid = node_id[(phase.number, step.number)]
            body.append(f'    {sid}["{label(f"Step {step.number}：{step.text}")}"]')
            declared.add(sid)
            if kind := mark_class(step.text):
                classes[kind].append(sid)
            for k, case in enumerate(step.cases, start=1):
                if case.kind in ("action", "end"):
                    cid = f"{sid}C{k}"
                    body.append(f'    {cid}("{label(case.result + "。" + case.mark)}")')
                    declared.add(cid)
                    if kind := mark_class(case.mark):
                        classes[kind].append(cid)
                uses_named = uses_named or case.kind == "named"
        body.append("  end")
    if uses_named:
        body.append('  NAMED(["回到點名那份檔案的步驟（去向執行時才知道）"])')
        declared.add("NAMED")
    body.append('  DONE(["結束"])')

    edges: list[tuple[str, str]] = []
    case_edges = 0
    for phase, step in order:
        sid = node_id[(phase.number, step.number)]
        nxt = following[sid]
        if not step.cases:
            body.append(f"  {sid} --> {nxt}")
            edges.append((sid, nxt))
        elif any(case.kind != "action" for case in step.cases):
            body.append(f'  {sid} -->|"其他情況"| {nxt}')
            edges.append((sid, nxt))
        for k, case in enumerate(step.cases, start=1):
            if case.kind == "back":
                target = node_id[case.target]
                text = label(case.condition, case.result if case.extra else "", case.mark)
            elif case.kind == "named":
                target = "NAMED"
                text = label(case.condition, case.result if case.extra else "", case.mark)
            else:
                target = f"{sid}C{k}"
                text = label(case.condition, case.mark)
            body.append(f'  {sid} -->|"{text}"| {target}')
            edges.append((sid, target))
            case_edges += 1
            if case.kind in ("action", "end"):
                after = "DONE" if case.kind == "end" else nxt
                body.append(f"  {target} --> {after}")
                edges.append((target, after))
    if classes["added"] or classes["rewritten"]:
        body.append("  classDef added fill:#e6f4ea,stroke:#1e8e3e,color:#000")
        body.append("  classDef rewritten fill:#fef7e0,stroke:#f29900,color:#000")
        for kind, members in classes.items():
            if members:
                body.append(f"  class {','.join(members)} {kind}")

    step_nodes = sum(1 for line in body if re.match(r"^    P\d+S\d+\[", line))
    assert step_nodes == len(order), f"{sop.name}: drew {step_nodes} step nodes for {len(order)} steps"
    assert case_edges == sum(len(step.cases) for _, step in order), f"{sop.name}: sub-case edges do not match"
    undeclared = {end for edge in edges for end in edge} - declared
    assert not undeclared, f"{sop.name}: edges reach undeclared nodes {sorted(undeclared)}"
    return "\n".join(body), step_nodes, case_edges


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("sources", nargs="+", type=Path, help="改動方案，或 SKILL.md、sops/ 底下的 SOP 檔")
    parser.add_argument("--output", type=Path, help="圖檔路徑；只傳入改動方案時，預設是第一份方案同資料夾的 流程圖.md")
    parser.add_argument("--max-problems", type=int, default=30, help="stderr 最多列出幾個畫不出來的問題")
    args = parser.parse_args()

    if args.output is None:
        if any(is_sop_file(path) for path in args.sources):
            parser.error("傳入 SKILL.md 或 sops/ 底下的 SOP 檔時，要用 --output 指定圖檔，免得圖寫進 skill 的資料夾")
        args.output = args.sources[0].parent / "流程圖.md"

    texts: list[list[str]] = []
    for path in args.sources:
        try:
            texts.append(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError) as error:
            reason = error.strerror if isinstance(error, OSError) else "不是 UTF-8"
            print(f"{path}: 讀不到（{reason}）", file=sys.stderr)
            return ExitCode.SOURCE_UNREADABLE

    problems = Problems()
    sops: list[Sop] = []
    for source, (path, lines) in enumerate(zip(args.sources, texts)):
        if is_sop_file(path):
            blocks = [(sop_file_name(path), [(number + 1, text) for number, text in enumerate(lines)])]
        else:
            blocks = blocks_from_plan(path, lines, source, problems)
        sops += [parse_sop(name, numbered, source, problems) for name, numbered in blocks]

    if problems.items:
        ordered = [message for _, _, message in sorted(problems.items, key=lambda item: (item[0], item[1]))]
        for message in ordered[: args.max_problems]:
            print(message, file=sys.stderr)
        if len(ordered) > args.max_problems:
            print(f"另有 {len(ordered) - args.max_problems} 個問題未列出；需要時用 --max-problems 調高", file=sys.stderr)
        return ExitCode.UNDRAWABLE

    sections, summary, colored = [], [], False
    for sop in sops:
        if sop.entry_table:
            sections.append(f"## `{sop.name}`\n\n入口表，不畫。\n")
            summary.append(f"{sop.name}：入口表，不畫")
            continue
        chart, steps, branches = draw(sop)
        colored = colored or "classDef" in chart
        sections.append(f"## `{sop.name}`\n\n```mermaid\n{chart}\n```\n")
        summary.append(f"{sop.name}：{len(sop.phases)} 個 Phase、{steps} 步、{branches} 條分支")

    output = args.output.resolve()
    header = ["# 流程圖", "", "來源：" + "、".join(str(path.resolve()) for path in args.sources)]
    if colored:
        header.append("圖例：綠底是標了（新增，問題 N）的步驟或子情境，黃底是標了（改寫，問題 N）的。")
    if output.is_dir() or not output.parent.is_dir() or any(output == path.resolve() for path in args.sources):
        print(f"{output}: 不能寫圖檔（是資料夾、資料夾不存在，或和輸入檔是同一個檔案）", file=sys.stderr)
        return ExitCode.OUTPUT_UNWRITABLE
    try:
        output.write_text("\n".join(header) + "\n\n" + "\n".join(sections), encoding="utf-8")
    except OSError as error:
        print(f"{output}: 寫不進圖檔（{error.strerror}）", file=sys.stderr)
        return ExitCode.OUTPUT_UNWRITABLE

    print(output)
    for line in summary:
        print(line)
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
