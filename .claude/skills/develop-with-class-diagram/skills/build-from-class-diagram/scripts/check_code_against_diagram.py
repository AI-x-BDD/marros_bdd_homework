# /// script
# requires-python = ">=3.10"
# ///
"""替按圖施工之後的檢查，比對 Mermaid 類別圖與 Python 程式中的類別、屬性與操作名稱，列出不一致的地方；程式只以 ast 解析，不匯入也不執行；不是 Python 的程式檔，列為未檢查。"""
import argparse
import ast
import enum
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

FENCE = re.compile(r"^\s*(`{3,}|~{3,})\s*(\S*)")
NAME = r"[A-Za-z_]\w*"
GENERIC = r"(?:~[^~]*~)?"
CLASS_LINE = re.compile(rf"^class\s+({NAME}){GENERIC}")
STEREOTYPE = re.compile(r"^<<(.+)>>\s*(" + NAME + r")?\s*$")
MEMBER_LINE = re.compile(rf"^({NAME}){GENERIC}\s*:\s*(.+)$")
ARROWS = r"<\|--|--\|>|<\|\.\.|\.\.\|>|\*--|--\*|o--|--o|<--|-->|<\.\.|\.\.>|--|\.\."
RELATION = re.compile(
    rf'^({NAME}){GENERIC}\s*(?:"[^"]*"\s*)?({ARROWS})\s*(?:"[^"]*"\s*)?({NAME}){GENERIC}\s*(?::.*)?$'
)
# Arrow -> which end holds the other: "left" means the class on the left holds the one on the right.
HOLDING = {"*--": "left", "o--": "left", "-->": "left", "--*": "right", "--o": "right", "<--": "right", "--": "both"}
CHANGES = ("新增", "修改", "刪除")
SKIPPED_KEYWORDS = ("direction", "note", "classDef", "style", "cssClass", "click", "link", "callback", "namespace")
SKIPPED_DIRS = {"__pycache__", "node_modules", "venv", "site-packages"}
OTHER_SOURCE = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".java", ".kt", ".kts", ".scala",
    ".go", ".rs", ".rb", ".php", ".cs", ".swift", ".m", ".mm", ".c", ".h", ".cc", ".cpp", ".hpp", ".dart",
}
PROPERTY_DECORATORS = {"property", "cached_property", "setter", "getter", "deleter"}


class ExitCode(enum.IntEnum):
    OK = 0
    DIAGRAM_NOT_FOUND = 3
    NO_CLASS_DIAGRAM = 4
    CODE_PATH_NOT_FOUND = 5
    MISMATCHED = 6


@dataclass
class DiagramClass:
    name: str
    change: str = ""
    attributes: set[str] = field(default_factory=set)
    operations: set[str] = field(default_factory=set)
    holds: set[str] = field(default_factory=set)


@dataclass
class CodeClass:
    name: str
    path: Path
    line: int
    attributes: dict[str, set[str]] = field(default_factory=dict)  # attribute -> class names in its type annotation
    operations: set[str] = field(default_factory=set)


def class_diagram_lines(text: str) -> list[str]:
    """Lines of every mermaid block whose first statement is classDiagram."""
    lines, block, fence = [], None, ""
    for raw in text.splitlines():
        match = FENCE.match(raw)
        if block is None:
            if match and match.group(2) == "mermaid":
                block, fence = [], match.group(1)
        elif match and raw.strip() == fence[0] * len(raw.strip()) and len(raw.strip()) >= len(fence):
            statements = [line.strip() for line in block if line.strip() and not line.strip().startswith("%%")]
            if statements and statements[0] in ("classDiagram", "classDiagram-v2"):
                lines += statements[1:]
            block = None
        else:
            block.append(raw)
    return lines


def member_name(text: str) -> tuple[str, str] | None:
    """('operation' | 'attribute', name) of one member line such as `+add(code) bool` or `+str code`."""
    text = text.strip().lstrip("+-#~").strip()
    if "(" in text:
        name = text[: text.index("(")].strip()
        kind = "operation"
    else:
        tokens = re.sub(r"~[^~]*~", "", text).split()
        name = tokens[-1].rstrip("$*") if tokens else ""
        kind = "attribute"
    return (kind, name) if re.fullmatch(NAME, name) else None


def parse_diagram(lines: list[str]) -> dict[str, DiagramClass]:
    classes: dict[str, DiagramClass] = {}

    def get(name: str) -> DiagramClass:
        return classes.setdefault(name, DiagramClass(name))

    def add_member(cls: DiagramClass, text: str) -> None:
        member = member_name(text)
        if member:
            (cls.operations if member[0] == "operation" else cls.attributes).add(member[1])

    def mark(cls: DiagramClass, stereotype: str) -> None:
        for change in CHANGES:
            if change in stereotype.split():
                cls.change = change

    body: DiagramClass | None = None
    for line in lines:
        if body is not None:
            if line.startswith("}"):
                body = None
            elif (stereotype := STEREOTYPE.match(line)) and not stereotype.group(2):
                mark(body, stereotype.group(1))
            else:
                add_member(body, line)
            continue
        if line.split()[0] in SKIPPED_KEYWORDS:
            continue
        if match := CLASS_LINE.match(line):
            cls = get(match.group(1))
            if inline := re.search(r"<<(.+?)>>", line):
                mark(cls, inline.group(1))
            if line.endswith("{"):
                body = cls
        elif (stereotype := STEREOTYPE.match(line)) and stereotype.group(2):
            mark(get(stereotype.group(2)), stereotype.group(1))
        elif match := RELATION.match(line):
            left, arrow, right = get(match.group(1)), match.group(2), get(match.group(3))
            side = HOLDING.get(arrow)
            if side in ("left", "both"):
                left.holds.add(right.name)
            if side in ("right", "both"):
                right.holds.add(left.name)
        elif match := MEMBER_LINE.match(line):
            add_member(get(match.group(1)), match.group(2))
    return classes


def annotation_names(node: ast.AST | None) -> set[str]:
    if node is None:
        return set()
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return set(re.findall(NAME, node.value))
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            names.add(child.id)
        elif isinstance(child, ast.Attribute):
            names.add(child.attr)
        elif isinstance(child, ast.Constant) and isinstance(child.value, str):
            names |= set(re.findall(NAME, child.value))
    return names


def decorator_names(function: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    names = set()
    for decorator in function.decorator_list:
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        if isinstance(target, ast.Name):
            names.add(target.id)
        elif isinstance(target, ast.Attribute):
            names.add(target.attr)
    return names


def self_attributes(function: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[str, set[str]]:
    """`self.<name>` assigned anywhere in a method, with the names in its annotation or in the annotated parameter it copies."""
    if not function.args.args or "staticmethod" in decorator_names(function):
        return {}
    self_name = function.args.args[0].arg
    parameters = {arg.arg: annotation_names(arg.annotation) for arg in function.args.args + function.args.kwonlyargs}
    found: dict[str, set[str]] = {}
    for node in ast.walk(function):
        if isinstance(node, ast.Assign):
            targets, annotation, value = node.targets, None, node.value
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            targets, annotation, value = [node.target], getattr(node, "annotation", None), node.value
        else:
            continue
        for target in targets:
            if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == self_name:
                names = annotation_names(annotation)
                if isinstance(value, ast.Name) and value.id in parameters:
                    names |= parameters[value.id]
                found.setdefault(target.attr, set()).update(names)
    return found


def code_class(node: ast.ClassDef, path: Path) -> CodeClass:
    cls = CodeClass(node.name, path, node.lineno)
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if decorator_names(item) & PROPERTY_DECORATORS:
                cls.attributes.setdefault(item.name, set()).update(annotation_names(item.returns))
            else:
                cls.operations.add(item.name)
            for name, types in self_attributes(item).items():
                cls.attributes.setdefault(name, set()).update(types)
        elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            cls.attributes.setdefault(item.target.id, set()).update(annotation_names(item.annotation))
        elif isinstance(item, ast.Assign):
            for target in item.targets:
                for name in ast.walk(target):
                    if isinstance(name, ast.Name):
                        cls.attributes.setdefault(name.id, set())
    return cls


def source_files(paths: list[Path]) -> tuple[list[Path], list[Path]]:
    """(Python files, other-language source files) under the given files and folders."""
    python, other = [], []
    for path in paths:
        if path.is_file():
            (python if path.suffix == ".py" else other).append(path)
            continue
        for folder, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIPPED_DIRS)  # prune, never descend
            for file in (Path(folder) / name for name in sorted(files)):
                if file.suffix == ".py":
                    python.append(file)
                elif file.suffix in OTHER_SOURCE:
                    other.append(file)
    return python, other


def compare(diagram: dict[str, DiagramClass], code: list[CodeClass]) -> list[str]:
    findings = []
    by_name: dict[str, list[CodeClass]] = {}
    for cls in code:
        by_name.setdefault(cls.name, []).append(cls)
    changed_files = {cls.path for cls in code if cls.name in diagram and diagram[cls.name].change in ("新增", "修改")}

    for drawn in diagram.values():
        found = by_name.get(drawn.name, [])
        if drawn.change == "刪除":
            findings += [f"{c.path}:{c.line}: 標 <<刪除>> 的 {drawn.name} 仍在程式中" for c in found]
            continue
        if not found:
            findings.append(f"{drawn.name}: 比對過的 Python 檔中找不到這個類別")
            continue
        for c in found:
            where = f"{c.path}:{c.line}: {drawn.name}"
            for kind, names, own, other in (
                ("操作", drawn.operations, set(c.operations), set(c.attributes)),
                ("屬性", drawn.attributes, set(c.attributes), set(c.operations)),
            ):
                for name in sorted(names - own):
                    if name in other:
                        findings.append(f"{where} 的 {name} 在類別圖上是{kind}，在程式中不是")
                    else:
                        findings.append(f"{where} 少了類別圖上的{kind} {name}")
            if drawn.change not in ("新增", "修改"):
                continue
            drawn_names = drawn.operations | drawn.attributes
            label = f"{c.path}:{c.line}: {drawn.change}的類別 {drawn.name}"
            for name in sorted(c.operations):
                if not name.startswith("_") and name not in drawn_names:
                    findings.append(f"{label} 多了類別圖未列的公開操作 {name}")
            for name, types in sorted(c.attributes.items()):
                held = types & drawn.holds  # the attribute that keeps an association drawn as an arrow
                if not name.startswith("_") and name not in drawn_names and not held:
                    findings.append(f"{label} 多了類別圖未列的公開屬性 {name}")

    for c in code:
        if c.path in changed_files and c.name not in diagram and not c.name.startswith("_"):
            findings.append(f"{c.path}:{c.line}: 類別圖未列的公開類別 {c.name}，與類別圖上新增或修改的類別在同一個檔案")
    return findings


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("diagram", type=Path, help="類別圖檔：Markdown 中有第一行是 classDiagram 的 mermaid code block")
    parser.add_argument("code_paths", nargs="+", type=Path, help="程式所在的資料夾或檔案；資料夾會往下搜尋，略過 . 開頭的資料夾、__pycache__、node_modules、venv")
    parser.add_argument("--max-findings", type=int, default=40, help="最多列出幾筆不一致與未檢查的檔案")
    args = parser.parse_args()

    if not args.diagram.is_file():
        print(f"{args.diagram}: 找不到類別圖檔", file=sys.stderr)
        return ExitCode.DIAGRAM_NOT_FOUND
    diagram = parse_diagram(class_diagram_lines(args.diagram.read_text(encoding="utf-8")))
    if not diagram:
        print(f"{args.diagram}: 無第一行是 classDiagram、畫了類別的 mermaid code block", file=sys.stderr)
        return ExitCode.NO_CLASS_DIAGRAM
    for path in args.code_paths:
        if not path.exists():
            print(f"{path}: 找不到程式的資料夾或檔案", file=sys.stderr)
            return ExitCode.CODE_PATH_NOT_FOUND

    python, other = source_files(args.code_paths)
    code, unchecked = [], [f"{path}: 不是 Python，未檢查" for path in other]
    for path in python:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError) as error:
            unchecked.append(f"{path}: 無法解析（{error.__class__.__name__}），未檢查")
            continue
        code += [code_class(node, path) for node in tree.body if isinstance(node, ast.ClassDef)]

    findings = compare(diagram, code)
    lines = findings + unchecked
    for line in lines[: args.max_findings]:
        print(line)
    if len(lines) > args.max_findings:
        print(f"另有 {len(lines) - args.max_findings} 筆未列出；需要時用 --max-findings 調高")
    if not findings:
        print(f"類別圖上的 {len(diagram)} 個類別，已與 {len(python)} 個 Python 檔比對，無不一致")
    return ExitCode.MISMATCHED if findings else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
