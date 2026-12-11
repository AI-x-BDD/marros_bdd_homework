# /// script
# requires-python = ">=3.10"
# ///
"""替建立或優化 skill 的最後檢查，列出 skill 點名了卻不存在的檔案，和沒有步驟點名的檔案；SKILL.md 和 sops/ 底下的 SOP 都算點名，skills/ 底下的子 skill 只看它的 SKILL.md。"""
import argparse
import enum
import re
import sys
from pathlib import Path

PART_DIRS = ("rules", "templates", "scripts", "sops")
NAMED_FILE = re.compile(r"`((?:rules|templates|scripts|sops|skills)/[^`\s<>{}]+\.[A-Za-z0-9]+)`")


class ExitCode(enum.IntEnum):
    OK = 0
    SKILL_UNREADABLE = 3
    BAD_REFERENCES = 4


def step_sources(skill_dir: Path) -> dict[str, str]:
    """SKILL.md plus every entry SOP under sops/, keyed by path inside the skill."""
    sources = {"SKILL.md": (skill_dir / "SKILL.md").read_text(encoding="utf-8")}
    for path in sorted((skill_dir / "sops").glob("*.md")):
        sources[path.relative_to(skill_dir).as_posix()] = path.read_text(encoding="utf-8")
    return sources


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
            sources = step_sources(skill_dir)
        except OSError as error:
            print(f"{skill_dir}: 讀不到 SKILL.md 或 sops/ 底下的 SOP（{error.strerror}）", file=sys.stderr)
            return ExitCode.SKILL_UNREADABLE
        name = skill_dir.resolve().name
        named = set()
        found = []
        for source, text in sources.items():
            for path in sorted(set(NAMED_FILE.findall(text))):
                named.add(path)
                if not (skill_dir / path).is_file():
                    found.append(f"{name}/{source}: 點名了不存在的檔案 {path}")
        found += [f"{name}/{path}: 沒有步驟點名" for path in part_files(skill_dir) if path not in named]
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
