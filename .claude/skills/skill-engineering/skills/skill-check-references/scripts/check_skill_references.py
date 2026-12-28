# /// script
# requires-python = ">=3.10"
# ///
"""替檢查引用的 Phase 1 Step 1，列出 skill 點名但不存在的檔案、無步驟點名的檔案、目標不存在的 Markdown 連結、用到卻未寫明的外面的 skill，與一個 skill 有多份 SOP 的地方；skills/ 底下的子 skill 只看它的 SKILL.md。"""
import argparse
import enum
import os
import re
import sys
from pathlib import Path

PART_DIRS = ("rules", "templates", "scripts")
PART_PATH = r"(?:rules|templates|scripts|skills)/[^`\s<>{}]+\.[A-Za-z0-9]+"
NAMED_FILE = re.compile(rf"`({PART_PATH}|\.\./[^`/\s<>{{}}]+/(?:SKILL\.md|{PART_PATH}))`")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
SOP_SECTION = re.compile(r"^# SOP[ \t]*$(.*?)(?=^# |\Z)", re.M | re.S)
FENCE = re.compile(r"^(`{3,})[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)
LINK = re.compile(r"\]\(([^)\s]+)\)")
COMPATIBILITY = re.compile(r"^compatibility:(.*(?:\n[ \t]+.*)*)", re.M)
LINKED_DIRS = ("rules",)  # templates/ hold model files whose links point into the skill they model


class ExitCode(enum.IntEnum):
    OK = 0
    SKILL_UNREADABLE = 3
    BAD_REFERENCES = 4


def skill_body(skill_dir: Path) -> tuple[str, str]:
    """SKILL.md split into frontmatter and body: only the body is a SOP that names files."""
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if not match:
        return "", text
    return match.group(1) + "\n", text[match.end():]


def sop_text(body: str) -> str:
    """The # SOP section without code blocks: only its steps name files; without one, the whole body."""
    section = SOP_SECTION.search(body)
    return FENCE.sub("", section.group(1) if section else body)


def structure_problems(skill_dir: Path, name: str, body: str) -> list[str]:
    """A skill keeps one SOP in SKILL.md."""
    found = []
    if (skill_dir / "sops").is_dir():
        found.append(f"{name}/sops/: 一個 skill 只能有一份 SOP，寫在 SKILL.md 的 # SOP")
    if re.search(r"^# 入口\s*$", body, re.M):
        found.append(f"{name}/SKILL.md: 有入口表；情境不同時，拆成子 skill，由外層 skill 交辦")
    if len(re.findall(r"^# SOP[ \t]*$", body, re.M)) > 1:
        found.append(f"{name}/SKILL.md: 有兩份以上的 # SOP；一個 skill 只能有一份")
    return found


def part_files(skill_dir: Path) -> list[str]:
    found = []
    for part in PART_DIRS:
        for path in sorted((skill_dir / part).rglob("*")):
            relative = path.relative_to(skill_dir)
            if path.is_file() and not any(p.startswith(".") or p == "__pycache__" for p in relative.parts):
                found.append(relative.as_posix())
    # A sub-skill's own rules and templates are named by its SOP, not this one's.
    found += [path.relative_to(skill_dir).as_posix() for path in sorted((skill_dir / "skills").glob("*/SKILL.md"))]
    return found


def sibling_names(skill_dir: Path) -> list[str]:
    """What every SKILL.md in skill_dir's skills/ names in its SOP; unreadable ones are checked on their own."""
    found = []
    for path in sorted((skill_dir / "skills").glob("*/SKILL.md")):
        try:
            _, body = skill_body(path.parent)
        except (OSError, UnicodeDecodeError):
            continue
        found += NAMED_FILE.findall(sop_text(body))
    return found


def named_by_siblings(skill_dir: Path) -> set[str]:
    """Files named from a neighbouring sub-skill as ../<name>/..., keyed like part_files.

    In skill_dir itself, that is its sub-skills naming each other's SKILL.md; when skill_dir is
    a sub-skill, it is its siblings naming its rules, templates or scripts.
    """
    named = {"skills/" + found[3:] for found in sibling_names(skill_dir) if found.startswith("../") and found.endswith("/SKILL.md")}
    if skill_dir.resolve().parent.name == "skills":
        prefix = f"../{skill_dir.resolve().name}/"
        named |= {found[len(prefix):] for found in sibling_names(skill_dir.resolve().parent.parent) if found.startswith(prefix)}
    return named


def link_problems(skill_dir: Path, name: str) -> list[str]:
    """Markdown links outside code blocks, in SKILL.md, the files beside it and rules/, whose target is missing."""
    files = sorted(skill_dir.glob("*.md")) + [p for part in LINKED_DIRS for p in sorted((skill_dir / part).rglob("*.md"))]
    found = []
    for path in files:
        try:
            text = FENCE.sub("", path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:|^#", target):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                found.append(f"{name}/{path.relative_to(skill_dir).as_posix()}: 連結的目標不存在 {target}")
    return found


def is_facade(skill_dir: Path) -> bool:
    """Whether no other skill holds this one in its skills/ folder."""
    parent = skill_dir.resolve().parent
    return not (parent.name == "skills" and (parent.parent / "SKILL.md").is_file())


def undeclared_skills(skill_dir: Path, name: str, frontmatter: str) -> list[str]:
    """Skills outside this one that its SKILL.md files or rules link to, but its compatibility line does not name.

    Whoever installs a skill reads only the outermost SKILL.md, so what a sub-skill needs is declared there.
    """
    if not is_facade(skill_dir):
        return []
    top = skill_dir.resolve()
    declared = COMPATIBILITY.search(frontmatter)
    words = set(re.findall(r"[A-Za-z0-9_-]+", declared.group(1))) if declared else set()
    users: dict[str, str] = {}
    for path in sorted(top.rglob("SKILL.md")) + sorted(top.rglob("rules/**/*.md")):
        try:
            text = FENCE.sub("", path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:|^#", target):
                continue
            linked = Path(os.path.normpath(path.parent / target.split("#")[0]))
            if linked.is_relative_to(top.parent) and not linked.is_relative_to(top):
                users.setdefault(linked.relative_to(top.parent).parts[0], path.relative_to(top).as_posix())
    return [f"{name}/SKILL.md: {user} 用到外面的 {other}，最上面的 compatibility 未寫明" for other, user in sorted(users.items()) if other not in words]


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("skill_dirs", nargs="+", type=Path, help="要檢查的 skill 資料夾，資料夾中須有 SKILL.md")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個不存在或無步驟點名的檔案")
    args = parser.parse_args()

    problems = []
    for skill_dir in args.skill_dirs:
        try:
            frontmatter, body = skill_body(skill_dir)
        except (OSError, UnicodeDecodeError) as error:
            reason = error.strerror if isinstance(error, OSError) else "不是 UTF-8"
            print(f"{skill_dir}: 讀不到 SKILL.md（{reason}）", file=sys.stderr)
            return ExitCode.SKILL_UNREADABLE
        name = skill_dir.resolve().name
        named = set(NAMED_FILE.findall(sop_text(body)))
        found = [f"{name}/SKILL.md: 點名了不存在的檔案 {path}" for path in sorted(named) if not (skill_dir / path).is_file()]
        found += structure_problems(skill_dir, name, body)
        found += link_problems(skill_dir, name)
        found += undeclared_skills(skill_dir, name, frontmatter)
        named_here = named | named_by_siblings(skill_dir)
        found += [f"{name}/{path}: 無步驟點名" for path in part_files(skill_dir) if path not in named_here]
        if not found:
            print(f"{name}: 點名的檔案都存在，每個檔案都有步驟點名，連結的目標都存在，用到的外面的 skill 都已寫明")
        problems += found

    for problem in problems[: args.max_problems]:
        print(problem)
    if len(problems) > args.max_problems:
        print(f"另有 {len(problems) - args.max_problems} 個問題未列出；需要時用 --max-problems 調高")
    return ExitCode.BAD_REFERENCES if problems else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
