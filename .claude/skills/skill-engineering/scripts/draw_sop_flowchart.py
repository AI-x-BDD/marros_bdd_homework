# /// script
# requires-python = ">=3.10"
# ///
"""替建立或優化 skill 時寫好改動方案的下一步，把方案「改好之後的 SOP」裡的每份 SOP，或直接傳入的 SKILL.md、sops/ 底下的 SOP 檔，畫成單一 HTML 檔的流程圖：Phase 和步驟的主幹在最左邊往下，if-then 往右開成樹，回頭從右邊繞回去。stdout 只交回圖檔路徑和每份 SOP 的數目，圖不經過呼叫它的 AI。"""
import argparse
import enum
import html
import re
import sys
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
VERB = re.compile(r"^(READ|RESEARCH|WRITE|THINK|DELEGATE|ASK) ")
END_PHRASES = ("到此結束", "不往下做")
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


def mark_class(text: str) -> str | None:
    matched = MARK.search(text)
    return MARK_CLASS[matched.group(1)] if matched else None


def classes(*names: str | None) -> str:
    return " ".join(name for name in names if name)


def fmt(text: str) -> str:
    """HTML-escape text and turn backtick spans into <code>."""
    return "".join(
        f"<code>{html.escape(part[1:-1])}</code>" if len(part) > 1 and part[0] == part[-1] == "`" else html.escape(part)
        for part in re.split(r"(`[^`]*`)", text)
    )


def step_html(text: str) -> str:
    matched = VERB.match(text)
    if not matched:
        return fmt(text)
    return f'<span class="verb">{matched.group(1)}</span>{fmt(text[matched.end():])}'


def assign_lanes(sop: Sop) -> tuple[dict[int, int], int]:
    """Give each back-jump a lane right of the flow; jumps whose step ranges overlap get different lanes, shorter ones inside."""
    order = {(phase.number, step.number): index for index, (phase, step) in enumerate((p, s) for p in sop.phases for s in p.steps)}
    spans = []
    for phase in sop.phases:
        for step in phase.steps:
            for case in step.cases:
                if case.kind == "back":
                    low, high = sorted((order[(phase.number, step.number)], order[case.target]))
                    spans.append((high - low, low, high, id(case)))
    lanes: list[list[tuple[int, int]]] = []
    chosen: dict[int, int] = {}
    for _, low, high, key in sorted(spans):
        for number, taken in enumerate(lanes):
            if all(high < start or end < low for start, end in taken):
                taken.append((low, high))
                chosen[key] = number
                break
        else:
            lanes.append([(low, high)])
            chosen[key] = len(lanes) - 1
    return chosen, len(lanes)


def render(index: int, sop: Sop) -> tuple[str, int, int]:
    """One SOP as boxes laid out by CSS; the page's script draws the wires from their real positions."""
    prefix = f"s{index}-"
    lanes, lane_count = assign_lanes(sop)
    ids: set[str] = set()
    targets: list[str] = []
    out: list[str] = []
    for phase in sop.phases:
        narrative = f'<div class="narr">{fmt(phase.narrative)}</div>' if phase.narrative else ""
        out.append(f'<div class="phase"><div class="phase-head">Phase {phase.number} -- {fmt(phase.title)}{narrative}</div><div class="steps">')
        for step in phase.steps:
            sid = f"{prefix}P{phase.number}S{step.number}"
            ids.add(sid)
            out.append(f'<div class="block"><div class="{classes("step", mark_class(step.text))}" id="{sid}"><span class="no">Step {step.number}</span>{step_html(step.text)}</div>')
            if step.cases:
                out.append('<div class="tree">')
                for case in step.cases:
                    attrs, tag = "", ""
                    if case.kind == "back":
                        target = f"{prefix}P{case.target[0]}S{case.target[1]}"
                        targets.append(target)
                        attrs = f' data-target="{target}" data-lane="{lanes[id(case)]}"'
                        tag = '<span class="tag back">↩ 回頭</span>'
                    elif case.kind == "named":
                        tag = '<span class="tag named">去向執行時才知道</span>'
                    elif case.kind == "end":
                        tag = '<span class="tag end">■ 結束</span>'
                    out.append(
                        f'<div class="{classes("case", case.kind, mark_class(case.mark))}"{attrs}>'
                        f'<div class="cond">如果{fmt(case.condition)}，</div><div class="res">就{fmt(case.result)}。{fmt(case.mark)}{tag}</div></div>'
                    )
                out.append("</div>")
            out.append("</div>")
        out.append("</div></div>")
    out.append(f'<div class="done" id="{prefix}DONE">結束</div>')
    body = "".join(out)

    steps = len(re.findall(r'<div class="step(?: [a-z]+)?" id=', body))
    cases = len(re.findall(r'<div class="case [a-z]+', body))
    assert steps == sum(len(phase.steps) for phase in sop.phases), f"{sop.name}: drew {steps} steps"
    assert cases == sum(len(step.cases) for phase in sop.phases for step in phase.steps), f"{sop.name}: drew {cases} sub-cases"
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
*{box-sizing:border-box}
body{margin:24px;font:14px/1.55 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;color:#e2e8f0;background:#0f172a}
h1{font-size:20px;margin:0 0 4px}
.src{color:#94a3b8;font-size:12px;margin:0 0 10px;word-break:break-all}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;color:#cbd5e1;margin:0 0 24px}
.legend i{display:inline-block;vertical-align:middle;margin-right:6px}
.lg-trunk{width:24px;height:3px;background:#e2e8f0}
.lg-step{width:24px;height:2px;background:#94a3b8}
.lg-branch{width:24px;height:2px;background:#64748b}
.lg-back{width:24px;height:2px;background:#fb923c}
.lg-added,.lg-rewritten{width:14px;height:12px;border-radius:3px;border:1.5px solid}
.lg-added{background:#14532d;border-color:#4ade80}
.lg-rewritten{background:#422006;border-color:#f59e0b}
section{margin:0 0 48px}
h2{font-size:16px;margin:0 0 14px}
h2 small{font-weight:400;color:#94a3b8;margin-left:10px;font-size:13px}
.entry{color:#94a3b8}
.canvas{position:relative;width:max-content}
.wires{position:absolute;left:0;top:0;overflow:visible}
.wires path{fill:none}
.w-trunk{stroke:#e2e8f0;stroke-width:3}
.w-step{stroke:#94a3b8;stroke-width:2}
.w-branch{stroke:#64748b;stroke-width:1.5}
.w-back{stroke:#fb923c;stroke-width:1.6}
.dot{fill:#e2e8f0}
.flow{position:relative}
.phase{padding:0 0 28px 28px}
.phase-head{width:496px;background:#1e293b;border:1.5px solid #e2e8f0;border-radius:10px;padding:8px 12px;font-weight:600}
.narr{font-weight:400;color:#94a3b8;margin-top:2px}
.steps{margin:24px 0 0 36px}
.block{margin:0 0 24px}
.block:last-child{margin-bottom:0}
.step{width:460px;background:#1e293b;border:1.5px solid #94a3b8;border-radius:8px;padding:8px 12px}
.no{font-weight:700;margin-right:6px}
.verb{display:inline-block;font:600 11px/1.7 ui-monospace,Menlo,Consolas,monospace;color:#0f172a;background:#cbd5e1;border-radius:4px;padding:0 5px;margin-right:6px}
.tree{margin:12px 0 0 70px}
.case{width:390px;background:#172033;border:1px solid #475569;border-radius:8px;padding:6px 10px;margin:0 0 8px;font-size:13.5px}
.case:last-child{margin-bottom:0}
.cond{font-weight:600}
.tag{display:inline-block;font-size:11.5px;line-height:1.5;border:1px solid;border-radius:4px;padding:0 6px;margin-left:6px}
.tag.back{color:#fdba74;border-color:#c2410c}
.tag.named{color:#c4b5fd;border-color:#7c3aed}
.tag.end{color:#fca5a5;border-color:#dc2626}
.step.added,.case.added{background:#14532d;border-color:#4ade80}
.step.rewritten,.case.rewritten{background:#422006;border-color:#f59e0b}
.done{display:inline-block;margin-left:28px;padding:4px 20px;border:1.5px solid #e2e8f0;border-radius:999px;font-weight:600;background:#1e293b}
code{font:12.5px ui-monospace,Menlo,Consolas,monospace;background:rgba(226,232,240,.1);border-radius:3px;padding:0 3px;word-break:break-all}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0L10,5L0,10z" fill="#94a3b8"/></marker>
<marker id="arrow-back" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0L10,5L0,10z" fill="#fb923c"/></marker>
</defs></svg>
<h1>流程圖</h1>
<p class="src">來源：@SOURCES@</p>
<div class="legend">
<span><i class="lg-trunk"></i>Phase 的主幹</span>
<span><i class="lg-step"></i>步驟的主幹，往下就是其他情況</span>
<span><i class="lg-branch"></i>這一步的 if-then</span>
<span><i class="lg-back"></i>回頭，從右邊繞回目標步驟</span>
@COLORS@</div>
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
function wire(pts,cls,arrow){return '<path class="'+cls+'" d="'+rounded(pts,8)+'"'+(arrow?' marker-end="url(#'+arrow+')"':'')+'/>';}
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
  canvas.querySelectorAll('.block').forEach(function(blk){
    var cases=[].map.call(blk.querySelectorAll('.case'),B);if(!cases.length)return;
    var s=B(blk.querySelector('.step')),BX=s.l+48,last=cases[cases.length-1];
    out.push(wire([[BX,s.b],[BX,last.cy],[last.l,last.cy]],'w-branch'));
    cases.slice(0,-1).forEach(function(c){out.push(wire([[BX,c.cy],[c.l,c.cy]],'w-branch'));});
  });
  var right=0;canvas.querySelectorAll('.step,.case').forEach(function(el){right=Math.max(right,B(el).r);});
  var seen={};
  canvas.querySelectorAll('.case.back').forEach(function(el){
    var c=B(el),id=el.dataset.target,t=B(document.getElementById(id)),k=seen[id]=(seen[id]||0)+1;
    var ty=Math.min(t.t+12+(k-1)*9,t.b-6),lx=right+24+Number(el.dataset.lane)*16;
    out.push(wire([[c.r,c.cy],[lx,c.cy],[lx,ty],[t.r,ty]],'w-back','arrow-back'));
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
COLORS = '<span><i class="lg-added"></i>標了（新增，問題 N）</span>\n<span><i class="lg-rewritten"></i>標了（改寫，問題 N）</span>\n'


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("sources", nargs="+", type=Path, help="改動方案，或 SKILL.md、sops/ 底下的 SOP 檔")
    parser.add_argument("--output", type=Path, help="圖檔路徑；只傳入改動方案時，預設是第一份方案同資料夾的 流程圖.html")
    parser.add_argument("--max-problems", type=int, default=30, help="stderr 最多列出幾個畫不出來的問題")
    args = parser.parse_args()

    if args.output is None:
        if any(is_sop_file(path) for path in args.sources):
            parser.error("傳入 SKILL.md 或 sops/ 底下的 SOP 檔時，要用 --output 指定圖檔，免得圖寫進 skill 的資料夾")
        args.output = args.sources[0].parent / "流程圖.html"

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
    for index, sop in enumerate(sops):
        name = html.escape(sop.name)
        if sop.entry_table:
            sections.append(f'<section><h2><code>{name}</code></h2><p class="entry">入口表，不畫。</p></section>')
            summary.append(f"{sop.name}：入口表，不畫")
            continue
        canvas, steps, branches = render(index, sop)
        colored = colored or ' added"' in canvas or ' rewritten"' in canvas
        counts = f"{len(sop.phases)} 個 Phase、{steps} 步、{branches} 條分支"
        sections.append(f"<section><h2><code>{name}</code><small>{counts}</small></h2>{canvas}</section>")
        summary.append(f"{sop.name}：{counts}")

    output = args.output.resolve()
    page = (
        PAGE.replace("@SOURCES@", "、".join(html.escape(str(path.resolve())) for path in args.sources))
        .replace("@COLORS@", COLORS if colored else "")
        .replace("@SECTIONS@", "\n".join(sections))
    )
    if output.is_dir() or not output.parent.is_dir() or any(output == path.resolve() for path in args.sources):
        print(f"{output}: 不能寫圖檔（是資料夾、資料夾不存在，或和輸入檔是同一個檔案）", file=sys.stderr)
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
