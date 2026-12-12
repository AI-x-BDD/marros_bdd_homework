# /// script
# requires-python = ">=3.10"
# ///
"""替檢查引用的 Phase 1 Step 1，列出 skill 點名了卻不存在的檔案、沒有步驟點名的檔案，和違反一個 skill 一份 SOP、點名了不該點名的 skill 的地方；skills/ 底下的子 skill 只看它的 SKILL.md。"""
import argparse
import enum
import re
import sys
from pathlib import Path

PART_DIRS = ("rules", "templates", "scripts")
NAMED_FILE = re.compile(r"`((?:rules|templates|scripts|skills)/[^`\s<>{}]+\.[A-Za-z0-9]+|\.\./[^`/\s<>{}]+/SKILL\.md)`")
NAMED_SKILL = re.compile(r"^(?:skills/[^/]+|\.\./[^/]+)/SKILL\.md$")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
ORCHESTRATOR_SUFFIX = "-orchestrator"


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


def is_orchestrator(skill_dir: Path, name: str) -> bool:
    """Nested orchestrators carry the suffix; the outermost skill keeps the name the skill system knows."""
    return name.endswith(ORCHESTRATOR_SUFFIX) or not (skill_dir.resolve().parent.parent / "SKILL.md").is_file()


def is_built_on(name: str, skills: list[str]) -> bool:
    """derive-rule may name ../form-rule: one sibling handling the same thing, never one of the same action."""
    if len(skills) != 1 or not skills[0].startswith("../"):
        return False
    base = skills[0].split("/")[1]
    return base != name and base.rsplit("-", 1)[-1] == name.rsplit("-", 1)[-1]


def structure_problems(skill_dir: Path, name: str, body: str, named: set[str]) -> list[str]:
    """A skill keeps one SOP in SKILL.md; only orchestrators and built-on skills name other skills."""
    found = []
    if (skill_dir / "sops").is_dir():
        found.append(f"{name}/sops/: 一個 skill 只能有一份 SOP，寫在 SKILL.md 的 # SOP")
    if re.search(r"^# 入口\s*$", body, re.M):
        found.append(f"{name}/SKILL.md: 有入口表；情境不同就拆成子 skill，由外層交辦")
    skills = sorted(path for path in named if NAMED_SKILL.match(path))
    if skills and not (is_orchestrator(skill_dir, name) or is_built_on(name, skills)):
        found.append(
            f"{name}/SKILL.md: 點名了不該點名的 skill（{'、'.join(skills)}）；只有指揮 skill"
            f"（放在別的 skill 底下的，名稱結尾 {ORCHESTRATOR_SUFFIX}），和建在同一層另一個 skill 之上的"
            "（例如 derive-rule 建在 form-rule 之上）能點名"
        )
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


def named_by_siblings(skill_dir: Path) -> set[str]:
    """Sub-skills a sibling among them names as ../<name>/SKILL.md, keyed like part_files."""
    named = set()
    for path in sorted((skill_dir / "skills").glob("*/SKILL.md")):
        try:
            _, body = skill_body(path.parent)
        except OSError:
            continue
        named |= {"skills/" + found[3:] for found in NAMED_FILE.findall(body) if found.startswith("../")}
    return named


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("skill_dirs", nargs="+", type=Path, help="要檢查的 skill 資料夾，資料夾裡要有 SKILL.md")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個不存在或沒有步驟點名的檔案")
    args = parser.parse_args()

    problems = []
    for skill_dir in args.skill_dirs:
        try:
            _, body = skill_body(skill_dir)
        except OSError as error:
            print(f"{skill_dir}: 讀不到 SKILL.md（{error.strerror}）", file=sys.stderr)
            return ExitCode.SKILL_UNREADABLE
        name = skill_dir.resolve().name
        named = set(NAMED_FILE.findall(body))
        found = [f"{name}/SKILL.md: 點名了不存在的檔案 {path}" for path in sorted(named) if not (skill_dir / path).is_file()]
        found += structure_problems(skill_dir, name, body, named)
        named_here = named | named_by_siblings(skill_dir)
        found += [f"{name}/{path}: 沒有步驟點名" for path in part_files(skill_dir) if path not in named_here]
        if not found:
            print(f"{name}: 點名的檔案都在，每個檔案都有步驟點名")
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
