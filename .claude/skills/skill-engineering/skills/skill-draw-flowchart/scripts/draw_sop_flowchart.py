# /// script
# requires-python = ">=3.10"
# ///
"""替畫流程圖的 Phase 1 Step 1，將交來的 SKILL.md 畫成單一 HTML 檔的流程圖：Phase 與步驟的主幹在最左側往下，子情境往右展開成樹，回頭從右側繞回；加上 --base 時，與 SOP 檔在該 commit 的版本比較，新增或改寫的步驟與子情境上色。stdout 只交回圖檔的路徑與每份 SOP 的數目，圖不經過執行它的代理。"""
import argparse
import difflib
import enum
import html
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

FENCE_OPEN = re.compile(r"^(`{3,})(.*)$")
PHASE = re.compile(r"^## Phase (\d+) -- (.+)$")
STEP = re.compile(r"^(\d+)\. (.+)$")
CASE = re.compile(r"^(?P<indent>[ \t]+)- (?:(?P<word>if|else if)：(?P<cond>.+)|(?P<last>else))\s*$")
MAX_DEPTH = 2  # a case may split once more; a third level means the step does too much
THEN = re.compile(r"^(?P<indent>[ \t]+)- then：(?P<result>.+)$")
OLD_CASE = re.compile(r"^[ \t]+- 如果.+，就")  # the one-line form SOPs used before if/then
BACK = re.compile(r"回到 Phase (\d+) Step (\d+)")
NAMED_BACK = re.compile(r"回到點名那份.+?的步驟")
VERB = re.compile(r"^(READ|RESEARCH|WRITE|THINK|DELEGATE) ")
PRECONDITION = re.compile(r"^([^，。]*(?<![耗小同即計準臨按及當平暫])時)，")  # older SOPs kept a whole-step precondition at the head of the main clause
LABEL_ORDER = ("前提", "目的", "輸入", "依照", "樣板", "範例", "對照", "檢查項目", "交回")  # the order an agent works through a step
LABEL = re.compile(r"^[ \t]+- (" + "|".join(LABEL_ORDER) + r")：(.*)$")  # form-sop writes everything but the action as labelled lines under the step
LABEL_ITEM = re.compile(r"^[ \t]{5,}- \S")  # one item of a label that holds several, one level deeper
LINK = re.compile(r"\[([^\]]+)\]\([^)\s]+\)")
END_PHRASES = ("到此結束", "不往下做")
MARK_CLASS = {"新增": "added", "改寫": "rewritten"}
SIMILAR = 0.5  # a changed line this similar to an old one in the same diff block counts as rewritten, not added


class ExitCode(enum.IntEnum):
    OK = 0
    SOURCE_UNREADABLE = 3
    UNDRAWABLE = 4
    OUTPUT_UNWRITABLE = 5
    BASE_UNREADABLE = 6


@dataclass
class Case:
    line_no: int
    condition: str
    result: str
    kind: str  # back | named | end | action | group, which has no result of its own but a further set of cases
    target: tuple[int, int] | None = None
    extra: bool = False
    change: str = ""  # 新增 | 改寫 against --base
    word: str = "if"  # if | else if | else
    indent: int = 0
    cases: list["Case"] = field(default_factory=list)

    @property
    def head(self) -> str:
        return f"{self.word}：{self.condition}" if self.condition else self.word

    @property
    def text(self) -> str:
        return f"{self.head} then：{self.result}。" if self.result else self.head


@dataclass
class Step:
    number: int
    text: str
    line_no: int
    cases: list[Case] = field(default_factory=list)
    pre: str = ""  # the 前提： label, when the step has one
    change: str = ""  # 新增 | 改寫 against --base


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


def all_cases(owner: Step | Case) -> list[Case]:
    """Every case under a step, a split case before the ones inside it."""
    return [found for case in owner.cases for found in (case, *all_cases(case))]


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


def sop_file_name(path: Path) -> str:
    resolved = path.resolve()
    if resolved.name == "SKILL.md":
        return f"{resolved.parent.name}/SKILL.md"
    return f"{resolved.parent.parent.name}/{resolved.parent.name}/{resolved.name}"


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
    last_label, after_case = -1, False  # where the current step's labels have reached
    pending: tuple[Case, str, int] | None = None  # a condition waiting for its then line or a further set of cases: case, text, indent
    opened: list[tuple[int, Case]] = []  # the split cases the current line is inside of, with their indents
    for line_no, text in region:
        if not text.strip():
            continue
        text = LINK.sub(r"\1", text)  # draw a Markdown link as its text
        if pending and (then := THEN.match(text)):
            case, _, indent = pending
            pending = None
            result = then.group("result").strip()
            if len(then.group("indent")) <= indent:
                found.at(source, name, line_no, "then 須寫在條件的下一層", text)
            elif not result.endswith("。"):
                found.at(source, name, line_no, "then 行須以句號結束", text)
            elif reason := settle_case(case, result[:-1]):
                found.at(source, name, line_no, reason, text)
            continue
        matched = CASE.match(text)
        if pending and matched and matched.group("word") == "if" and len(matched.group("indent")) > pending[2]:
            pending[0].kind = "group"
            opened.append((pending[2], pending[0]))
            pending = None
        if pending:
            found.at(source, name, pending[0].line_no, "條件的下一行須是 then，或往內縮一層的 if", pending[1])
            pending = None
        if matched := PHASE.match(text):
            phase = Phase(int(matched.group(1)), matched.group(2).strip(), line_no)
            sop.phases.append(phase)
        elif matched := STEP.match(text):
            if phase is None:
                found.at(source, name, line_no, "在 Phase 標題之前的步驟", text)
            else:
                phase.steps.append(Step(int(matched.group(1)), matched.group(2).strip(), line_no))
                last_label, after_case, opened = -1, False, []
                if BACK.search(text) or NAMED_BACK.search(text):
                    found.at(source, name, line_no, "回頭須寫成步驟底下的子情境", text)
        elif matched := CASE.match(text):
            if phase is None or not phase.steps:
                found.at(source, name, line_no, "不在步驟底下的子情境", text)
                continue
            after_case = True
            indent, word, condition = len(matched.group("indent")), matched.group("word") or "else", (matched.group("cond") or "").strip()
            while opened and opened[-1][0] >= indent:
                opened.pop()
            siblings = opened[-1][1].cases if opened else phase.steps[-1].cases
            if condition.endswith(("，", "。")):
                found.at(source, name, line_no, "條件行的結尾不加標點", text)
            if siblings and siblings[-1].indent != indent:
                found.at(source, name, line_no, "縮排與同一組的其他條件不同", text)
            elif word != "if" and (not siblings or siblings[-1].word == "else"):
                found.at(source, name, line_no, f"{word} 的前面須有同一層的 if", text)
            if len(opened) >= MAX_DEPTH:
                found.at(source, name, line_no, f"子情境最多 {MAX_DEPTH} 層", text)
            case = Case(line_no, condition.rstrip("，。"), "", "action", word=word, indent=indent)
            siblings.append(case)
            pending = (case, text, indent)
        elif THEN.match(text):
            found.at(source, name, line_no, "then 須寫在條件的下一行", text)
        elif OLD_CASE.match(text):
            found.at(source, name, line_no, "子情境須寫成「if：」與下一層的「then：」", text)
        elif matched := LABEL.match(text):
            if phase is None or not phase.steps:
                found.at(source, name, line_no, "不在步驟底下的標籤行", text)
                continue
            rank = LABEL_ORDER.index(matched.group(1))
            if after_case:
                found.at(source, name, line_no, "標籤行須寫在子情境之前", text)
            elif rank <= last_label:
                found.at(source, name, line_no, "標籤重複，或未依照順序：" + "、".join(LABEL_ORDER), text)
            last_label = max(last_label, rank)
            if matched.group(1) == "前提":
                phase.steps[-1].pre = matched.group(2).strip()
        elif LABEL_ITEM.match(text) and phase is not None and phase.steps:
            continue
        elif phase is not None and not phase.steps and phase.narrative is None:
            phase.narrative = text.strip()
        else:
            found.at(source, name, line_no, "認不出的行", text)

    if pending:
        found.at(source, name, pending[0].line_no, "條件的下一行須是 then，或往內縮一層的 if", pending[1])
    if not sop.phases or not any(p.steps for p in sop.phases):
        first = numbered[0][0] if numbered else 0
        problems.add(source, first, f"{name}：整份認不出 Phase 或步驟")
        return sop
    problems.items += found.items
    check_numbers(sop, source, problems)
    return sop


def settle_case(case: Case, result: str) -> str | None:
    """Fill in where the case goes; returns why it cannot be drawn."""
    backs = BACK.findall(result)
    if len(backs) > 1:
        return "一個子情境有兩個以上的回頭"
    case.result = result
    if backs:
        case.kind, case.target = "back", (int(backs[0][0]), int(backs[0][1]))
        case.extra = result != f"回到 Phase {case.target[0]} Step {case.target[1]}"
    elif named := NAMED_BACK.search(result):
        case.kind, case.extra = "named", result != named.group(0)
    elif re.search(r"(?<![改退送交放])回到(?!的)", result):
        return "認不出回到哪一步，須寫成回到 Phase X Step Y"
    elif any(phrase in result for phrase in END_PHRASES):
        case.kind = "end"
    return None


def check_numbers(sop: Sop, source: int, problems: Problems) -> None:
    seen_phases: set[int] = set()
    steps: set[tuple[int, int]] = set()
    for phase in sop.phases:
        if phase.number in seen_phases:
            problems.add(source, phase.line_no, f"{sop.name} 第 {phase.line_no} 行：重複的 Phase 編號：Phase {phase.number}")
        seen_phases.add(phase.number)
        if not phase.steps:
            problems.add(source, phase.line_no, f"{sop.name} 第 {phase.line_no} 行：Phase {phase.number} 底下無步驟")
        numbers: set[int] = set()
        for step in phase.steps:
            if step.number in numbers:
                problems.add(source, step.line_no, f"{sop.name} 第 {step.line_no} 行：重複的步驟編號：Step {step.number}")
            numbers.add(step.number)
            steps.add((phase.number, step.number))
    for phase in sop.phases:
        for step in phase.steps:
            for case in all_cases(step):
                if case.kind == "back" and case.target not in steps:
                    problems.add(
                        source,
                        case.line_no,
                        f"{sop.name} 第 {case.line_no} 行：回到的 Phase {case.target[0]} Step {case.target[1]} 不存在：{case.text}",
                    )


def lines_at(path: Path, base: str) -> list[str] | None:
    """The file's lines at commit `base`: empty when the file is not there yet, None when git or the commit is unavailable."""
    def git(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-C", str(path.resolve().parent), *args], capture_output=True, encoding="utf-8", errors="replace")

    try:
        if git("rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode != 0:
            return None
        shown = git("show", f"{base}:./{path.name}")
    except OSError:
        return None
    return shown.stdout.splitlines() if shown.returncode == 0 else []


def mark_changes(old: Sop, new: Sop) -> None:
    """Mark each step and sub-case of `new` 新增 or 改寫 against `old`; renumbering alone marks nothing."""
    def items(sop: Sop) -> list[tuple[Step | Case, tuple[str, str]]]:
        found: list[tuple[Step | Case, tuple[str, str]]] = []
        for phase in sop.phases:
            for step in phase.steps:
                found.append((step, ("step", step.text)))
                found += [(case, ("case", case.text)) for case in all_cases(step)]
        return found

    before = [key for _, key in items(old)]
    after = items(new)
    matcher = difflib.SequenceMatcher(None, before, [key for _, key in after], autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal" or tag == "delete":
            continue
        for item, (kind, text) in after[j1:j2]:
            similar = any(
                old_kind == kind and difflib.SequenceMatcher(None, old_text, text, autojunk=False).ratio() >= SIMILAR
                for old_kind, old_text in before[i1:i2]
            )
            item.change = "改寫" if similar else "新增"


def classes(*names: str | None) -> str:
    return " ".join(name for name in names if name)


def fmt(text: str) -> str:
    """HTML-escape text and turn backtick spans into <code>."""
    return "".join(
        f"<code>{html.escape(part[1:-1])}</code>" if len(part) > 1 and part[0] == part[-1] == "`" else html.escape(part)
        for part in re.split(r"(`[^`]*`)", text)
    )


def precondition(text: str) -> re.Match[str] | None:
    """The whole-step precondition after the verb, e.g. "方案改了 SOP 時，"; when it fails, the step is skipped."""
    matched = VERB.match(text)
    return PRECONDITION.match(text[matched.end():]) if matched else None


def step_html(text: str, pre: str = "") -> str:
    matched = VERB.match(text)
    if not matched:
        return fmt(text)
    verb, rest = matched.group(1), text[matched.end():]
    chip = f'<span class="verb v-{verb.lower()}">{verb}</span>'
    if pre:
        return f'{chip}<span class="pre">{fmt(pre)}</span>，{fmt(rest)}'
    pre = PRECONDITION.match(rest)
    if pre:
        return f'{chip}<span class="pre">{fmt(pre.group(1))}</span>，{fmt(rest[pre.end():])}'
    return chip + fmt(rest)


BACK_COLORS = ("#e0823d", "#539bf5", "#e275ad", "#57ab5a", "#b083f0", "#c69026", "#39c5cf")


def back_spans(sop: Sop) -> list[tuple[int, int, int]]:
    """Each back-jump as (low, high, case id): the step-order range it covers, in document order."""
    order = {(phase.number, step.number): index for index, (phase, step) in enumerate((p, s) for p in sop.phases for s in p.steps)}
    spans = []
    for phase in sop.phases:
        for step in phase.steps:
            for case in all_cases(step):
                if case.kind == "back":
                    low, high = sorted((order[(phase.number, step.number)], order[case.target]))
                    spans.append((low, high, id(case)))
    return spans


def overlaps(a: tuple[int, int, int], b: tuple[int, int, int]) -> bool:
    """Ranges that touch count as overlapping: their lines would meet at the shared step."""
    return not (a[1] < b[0] or b[1] < a[0])


def assign_lanes(spans: list[tuple[int, int, int]]) -> tuple[dict[int, int], int]:
    """Give each back-jump a lane right of the flow; jumps whose step ranges overlap get different lanes, shorter ones inside."""
    lanes: list[list[tuple[int, int, int]]] = []
    chosen: dict[int, int] = {}
    for span in sorted(spans, key=lambda span: (span[1] - span[0], span[0], span[1])):
        for number, taken in enumerate(lanes):
            if not any(overlaps(span, other) for other in taken):
                taken.append(span)
                chosen[span[2]] = number
                break
        else:
            lanes.append([span])
            chosen[span[2]] = len(lanes) - 1
    return chosen, len(lanes)


def assign_colors(spans: list[tuple[int, int, int]]) -> dict[int, int]:
    """Give each back-jump the next palette colour that no overlapping jump has, so lines that can cross never share a colour."""
    chosen: dict[int, int] = {}
    done: list[tuple[int, int, int]] = []
    start = 0
    for span in spans:
        taken = {chosen[other[2]] for other in done if overlaps(span, other)}
        color = next((c % len(BACK_COLORS) for c in range(start, start + len(BACK_COLORS)) if c % len(BACK_COLORS) not in taken), start % len(BACK_COLORS))
        chosen[span[2]] = color
        done.append(span)
        start = color + 1
    return chosen


def render(index: int, sop: Sop) -> tuple[str, int, int]:
    """One SOP as boxes laid out by CSS; the page's script draws the wires from their real positions."""
    prefix = f"s{index}-"
    spans = back_spans(sop)
    lanes, lane_count = assign_lanes(spans)
    colors = assign_colors(spans)
    ids: set[str] = set()
    targets: list[str] = []
    out: list[str] = []

    def draw_cases(cases: list[Case]) -> None:
        if not cases:
            return
        out.append('<div class="tree">')
        for case in cases:
            attrs, tag = "", ""
            if case.kind == "back":
                target = f"{prefix}P{case.target[0]}S{case.target[1]}"
                targets.append(target)
                color = colors[id(case)]
                attrs = f' data-target="{target}" data-lane="{lanes[id(case)]}" data-color="{color}" style="--c:{BACK_COLORS[color]}"'
                tag = '<span class="tag back">↩ 回頭</span>'
            elif case.kind == "named":
                tag = '<span class="tag named">去向執行時才知道</span>'
            elif case.kind == "end":
                tag = '<span class="tag end">■ 結束</span>'
            result = f'<div class="res">then：{fmt(case.result)}。{tag}</div>' if case.result else ""
            out.append(f'<div class="{classes("case", case.kind, MARK_CLASS.get(case.change))}"{attrs}><div class="cond">{fmt(case.head)}</div>{result}</div>')
            draw_cases(case.cases)
        out.append("</div>")

    for phase in sop.phases:
        narrative = f'<div class="narr">{fmt(phase.narrative)}</div>' if phase.narrative else ""
        out.append(f'<div class="phase"><div class="phase-head">Phase {phase.number} -- {fmt(phase.title)}{narrative}</div><div class="steps">')
        for step in phase.steps:
            sid = f"{prefix}P{phase.number}S{step.number}"
            ids.add(sid)
            out.append(f'<div class="block"><div class="{classes("step", "optional" if step.pre or precondition(step.text) else None, MARK_CLASS.get(step.change))}" id="{sid}"><span class="no">Step {step.number}</span>{step_html(step.text, step.pre)}</div>')
            draw_cases(step.cases)
            out.append("</div>")
        out.append("</div></div>")
    out.append(f'<div class="done" id="{prefix}DONE">結束</div>')
    body = "".join(out)

    steps = len(re.findall(r'<div class="step(?: [a-z]+)*" id=', body))
    cases = len(re.findall(r'<div class="case [a-z]+', body))
    assert steps == sum(len(phase.steps) for phase in sop.phases), f"{sop.name}: drew {steps} steps"
    assert cases == sum(len(all_cases(step)) for phase in sop.phases for step in phase.steps), f"{sop.name}: drew {cases} sub-cases"
    missing = set(targets) - ids
    assert not missing, f"{sop.name}: back-jumps reach missing steps {sorted(missing)}"
    canvas = f'<div class="canvas"><svg class="wires"></svg><div class="flow" style="padding-right:{lane_count * 16 + 48}px">{body}</div></div>'
    return canvas, steps, cases


PAGE = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="dark">
<title>流程圖</title>
<style>
:root{--bg:#22272e;--surface:#2d333b;--case:#262c33;--text:#adbac7;--muted:#909dab;--line:#768390;--branch:#6b7684;--edge:#545d68;--pre:#56d4dd}
*{box-sizing:border-box}
body{margin:24px;font:14pt/1.6 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;color:var(--text);background:var(--bg)}
h1{font-size:1.45em;margin:0 0 4px}
.src{color:var(--muted);font-size:.8em;margin:0 0 10px;word-break:break-all}
.legend{font-size:.86em;color:var(--muted);margin:0 0 28px}
.lg-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px;margin:0 0 6px}
.lg-row>b{color:var(--text);min-width:3em}
.legend i{display:inline-block;vertical-align:middle;margin-right:6px}
.lg-trunk{width:24px;height:3px;background:var(--muted)}
.lg-step{width:24px;height:2px;background:var(--line)}
.lg-branch{width:24px;height:2px;background:var(--branch)}
.lg-back{width:42px;height:3px;background:linear-gradient(90deg,@BACKSTRIPES@)}
.lg-box{width:16px;height:13px;border-radius:3px;border:1.5px solid var(--edge);background:var(--surface)}
.lg-optional{border-style:dashed}
.lg-added{background:#273b2f;border-color:#57ab5a}
.lg-rewritten{background:#3a3222;border-color:#c69026}
section{margin:0 0 48px}
h2{font-size:1.15em;margin:0 0 14px}
h2 small{font-weight:400;color:var(--muted);margin-left:10px;font-size:.8em}
.entry{color:var(--muted)}
.canvas{position:relative;width:max-content}
.wires{position:absolute;left:0;top:0;overflow:visible}
.wires path{fill:none}
.w-trunk{stroke:var(--muted);stroke-width:3}
.w-step{stroke:var(--line);stroke-width:2}
.w-branch{stroke:var(--branch);stroke-width:1.5}
.w-back{stroke-width:1.8}
.dot{fill:var(--muted)}
.flow{position:relative}
.phase{padding:0 0 28px 28px}
.phase-head{width:676px;background:var(--surface);border:1.5px solid var(--line);border-radius:10px;padding:8px 12px;font-weight:600}
.narr{font-weight:400;color:var(--muted);margin-top:2px}
.steps{margin:24px 0 0 36px}
.block{margin:0 0 24px}
.block:last-child{margin-bottom:0}
.step{width:640px;background:var(--surface);border:1.5px solid var(--edge);border-radius:8px;padding:8px 12px}
.step.optional{border-style:dashed}
.pre{color:var(--pre);font-weight:600}
.no{font-weight:700;margin-right:6px}
.verb{display:inline-block;font:600 .76em/1.6 ui-monospace,Menlo,Consolas,monospace;color:var(--text);border:1.5px solid var(--v);border-radius:4px;padding:0 5px;margin-right:6px;vertical-align:1px}
.v-read{--v:#6cb6ff}
.v-research{--v:#eac55f}
.v-write{--v:#8ddb8c}
.v-think{--v:#dcbdfb}
.v-delegate{--v:#f69d50}
.tree{margin:12px 0 0 70px}
.case{width:570px;background:var(--case);border:1px solid var(--edge);border-radius:8px;padding:6px 10px;margin:0 0 8px;font-size:.95em}
.case.back{border-right:3px solid var(--c)}
.case:last-child{margin-bottom:0}
.tree .tree{margin:0 0 8px 46px}
.tree .tree:last-child{margin-bottom:0}
.tree .tree .case{width:524px}
.cond{font-weight:600}
.tag{display:inline-block;font-size:.8em;line-height:1.5;border:1px solid;border-radius:4px;padding:0 6px;margin-left:6px}
.tag.back{color:var(--c);border-color:var(--c)}
.tag.named{color:#b083f0;border-color:#6e40c9}
.tag.end{color:#e5534b;border-color:#ad2e2c}
.step.added,.case.added{background:#273b2f;border-color:#57ab5a}
.step.rewritten,.case.rewritten{background:#3a3222;border-color:#c69026}
.case.back.added,.case.back.rewritten{border-right-color:var(--c)}
.done{display:inline-block;margin-left:28px;padding:4px 20px;border:1.5px solid var(--line);border-radius:999px;font-weight:600;background:var(--surface)}
code{font:.9em ui-monospace,Menlo,Consolas,monospace;background:rgba(99,110,123,.3);border-radius:3px;padding:0 3px;overflow-wrap:anywhere}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0L10,5L0,10z" fill="#768390"/></marker>
@BACKMARKERS@</defs></svg>
<h1>流程圖</h1>
<p class="src">來源：@SOURCES@</p>
<div class="legend">
<div class="lg-row"><b>線</b>
<span><i class="lg-trunk"></i>Phase 的主幹</span>
<span><i class="lg-step"></i>步驟的主幹，往下就是其他情況</span>
<span><i class="lg-branch"></i>這一步的子情境；一組 if、else if、else 由上往下看，只走第一個符合的</span>
<span><i class="lg-back"></i>回頭，從右邊繞回目標步驟；線、箭頭、卡片右緣與標籤同色</span></div>
<div class="lg-row"><b>框</b>
<span><i class="lg-box lg-optional"></i>虛線框、<span class="pre">青色字</span>：這一步的前提，不成立就整步不做</span></div>
<div class="lg-row"><b>動詞</b>
<span><span class="verb v-read">READ</span>讀取檔案</span>
<span><span class="verb v-research">RESEARCH</span>尋訪外部資源</span>
<span><span class="verb v-write">WRITE</span>撰寫檔案</span>
<span><span class="verb v-think">THINK</span>延伸思考</span>
<span><span class="verb v-delegate">DELEGATE</span>委派給腳本或其他 skill</span></div>
<div class="lg-row"><b>底色</b>
<span><i class="lg-box"></i>Phase、步驟與子情境的卡片</span>
@COLORS@<span><code>灰底</code>檔名、路徑和指令</span></div>
</div>
@SECTIONS@
<script>
(function(){
function box(el,base){var r=el.getBoundingClientRect(),b=base.getBoundingClientRect();return{l:r.left-b.left,t:r.top-b.top,r:r.right-b.left,b:r.bottom-b.top,cy:(r.top+r.bottom)/2-b.top};}
function rounded(pts,rad){
  var p=pts.filter(function(q,i){return i===0||q[0]!==pts[i-1][0]||q[1]!==pts[i-1][1];});
  var d='M'+p[0][0]+','+p[0][1];
  for(var i=1;i<p.length-1;i++){
    var a=p[i-1],c=p[i],n=p[i+1],d1=Math.hypot(c[0]-a[0],c[1]-a[1]),d2=Math.hypot(n[0]-c[0],n[1]-c[1]),r=Math.min(rad,d1/2,d2/2);
    d+=' L'+(c[0]-(c[0]-a[0])/d1*r)+','+(c[1]-(c[1]-a[1])/d1*r)+' Q'+c[0]+','+c[1]+' '+(c[0]+(n[0]-c[0])/d2*r)+','+(c[1]+(n[1]-c[1])/d2*r);
  }
  var z=p[p.length-1];return d+' L'+z[0]+','+z[1];
}
function wire(pts,cls,arrow,color){return '<path class="'+cls+'"'+(color?' style="stroke:'+color+'"':'')+' d="'+rounded(pts,8)+'"'+(arrow?' marker-end="url(#'+arrow+')"':'')+'/>';}
function draw(canvas){
  var svg=canvas.querySelector('.wires'),B=function(el){return box(el,canvas);},out=[],TX=12;
  svg.setAttribute('width',canvas.scrollWidth);svg.setAttribute('height',canvas.scrollHeight);
  var heads=[].map.call(canvas.querySelectorAll('.phase-head'),B),done=B(canvas.querySelector('.done'));
  out.push(wire([[TX,heads[0].cy],[TX,done.cy]],'w-trunk'));
  heads.concat([done]).forEach(function(h){out.push(wire([[TX,h.cy],[h.l,h.cy]],'w-trunk'));out.push('<circle class="dot" cx="'+TX+'" cy="'+h.cy+'" r="5"/>');});
  canvas.querySelectorAll('.phase').forEach(function(ph){
    var head=B(ph.querySelector('.phase-head')),steps=[].map.call(ph.querySelectorAll('.step'),B),SX=steps[0].l+24,prev=head.b;
    steps.forEach(function(s){out.push(wire([[SX,prev],[SX,s.t]],'w-step','arrow'));prev=s.b;});
    var pb=B(ph).b-12;out.push(wire([[SX,prev],[SX,pb],[TX,pb]],'w-step'));
  });
  canvas.querySelectorAll('.tree').forEach(function(tree){
    var cases=[].map.call(tree.querySelectorAll(':scope>.case'),B),from=tree.previousElementSibling;
    var s=B(from),BX=s.l+(from.classList.contains('step')?48:24),last=cases[cases.length-1];
    out.push(wire([[BX,s.b],[BX,last.cy],[last.l,last.cy]],'w-branch'));
    cases.slice(0,-1).forEach(function(c){out.push(wire([[BX,c.cy],[c.l,c.cy]],'w-branch'));});
  });
  var right=0;canvas.querySelectorAll('.step,.case').forEach(function(el){right=Math.max(right,B(el).r);});
  var seen={};
  canvas.querySelectorAll('.case.back').forEach(function(el){
    var c=B(el),id=el.dataset.target,t=B(document.getElementById(id)),k=seen[id]=(seen[id]||0)+1;
    var ty=Math.min(t.t+12+(k-1)*9,t.b-6),lx=right+24+Number(el.dataset.lane)*16;
    out.push(wire([[c.r,c.cy],[lx,c.cy],[lx,ty],[t.r,ty]],'w-back','arrow-back-'+el.dataset.color,el.style.getPropertyValue('--c')));
  });
  svg.innerHTML=out.join('');
}
function all(){document.querySelectorAll('.canvas').forEach(draw);}
window.addEventListener('load',all);window.addEventListener('resize',all);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(all);
})();
</script>
</body>
</html>
"""
BASE_COLORS = '<span><i class="lg-box lg-added"></i>和 @BASE@ 比，新增的</span>\n<span><i class="lg-box lg-rewritten"></i>和 @BASE@ 比，改寫的</span>\n'
BACK_MARKERS = "".join(
    f'<marker id="arrow-back-{index}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0L10,5L0,10z" fill="{color}"/></marker>\n'
    for index, color in enumerate(BACK_COLORS)
)
BACK_STRIPES = ",".join(f"{color} {index * 100 // len(BACK_COLORS)}% {(index + 1) * 100 // len(BACK_COLORS)}%" for index, color in enumerate(BACK_COLORS))


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("sources", nargs="+", type=Path, help="要畫的 SKILL.md；尚未拆開的舊 skill，也可傳入 sops/ 底下的 SOP 檔")
    parser.add_argument("--output", type=Path, required=True, help="圖檔的路徑，位於 skill 的資料夾以外")
    parser.add_argument("--base", help="commit；與 SOP 檔在該 commit 的版本比較，新增或改寫的步驟與子情境上色")
    parser.add_argument("--max-problems", type=int, default=30, help="stderr 最多列出幾個畫不出來的問題")
    args = parser.parse_args()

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
        name = sop_file_name(path)
        sop = parse_sop(name, [(number + 1, text) for number, text in enumerate(lines)], source, problems)
        if args.base:
            old_lines = lines_at(path, args.base)
            if old_lines is None:
                print(f"{path}: 讀不到 {args.base} 的版本（不是 git 的 repo、未安裝 git，或無此 commit）", file=sys.stderr)
                return ExitCode.BASE_UNREADABLE
            mark_changes(parse_sop(name, [(number + 1, text) for number, text in enumerate(old_lines)], source, Problems()), sop)
        sops.append(sop)

    if problems.items:
        ordered = [message for _, _, message in sorted(problems.items, key=lambda item: (item[0], item[1]))]
        for message in ordered[: args.max_problems]:
            print(message, file=sys.stderr)
        if len(ordered) > args.max_problems:
            print(f"另有 {len(ordered) - args.max_problems} 個問題未列出；需要時用 --max-problems 調高", file=sys.stderr)
        return ExitCode.UNDRAWABLE

    sections, summary, colored = [], [], False
    for index, sop in enumerate(sops):
        name = html.escape(sop.name)
        if sop.entry_table:
            sections.append(f'<section><h2><code>{name}</code></h2><p class="entry">入口表，不畫。</p></section>')
            summary.append(f"{sop.name}：入口表，不畫")
            continue
        canvas, steps, branches = render(index, sop)
        colored = colored or ' added"' in canvas or ' rewritten"' in canvas
        counts = f"{len(sop.phases)} 個 Phase、{steps} 步、{branches} 個子情境"
        sections.append(f"<section><h2><code>{name}</code><small>{counts}</small></h2>{canvas}</section>")
        summary.append(f"{sop.name}：{counts}")

    output = args.output.resolve()
    page = (
        PAGE.replace("@SOURCES@", "、".join(html.escape(str(path.resolve())) for path in args.sources))
        .replace("@BACKMARKERS@", BACK_MARKERS)
        .replace("@BACKSTRIPES@", BACK_STRIPES)
        .replace("@COLORS@", BASE_COLORS.replace("@BASE@", html.escape(args.base)) if colored else "")
        .replace("@SECTIONS@", "\n".join(sections))
    )
    if output.is_dir() or not output.parent.is_dir() or any(output == path.resolve() for path in args.sources):
        print(f"{output}: 無法寫入圖檔（是資料夾、資料夾不存在，或與輸入檔是同一個檔案）", file=sys.stderr)
        return ExitCode.OUTPUT_UNWRITABLE
    try:
        output.write_text(page, encoding="utf-8")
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
