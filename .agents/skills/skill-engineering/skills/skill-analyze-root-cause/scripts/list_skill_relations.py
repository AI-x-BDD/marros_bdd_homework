# /// script
# requires-python = ">=3.10"
# ///
"""替找根因的 Phase 1 Step 2 決定重演的範圍：列出每個 skill 的 SOP 點名的 skill，與點名它的 skill。SKILL.md 刪除開頭的 description 後計入，sops/ 底下的 SOP 也計入；同一個 skills 資料夾底下巢狀的 skill 也計入。"""
import argparse
import enum
import re
import sys
from pathlib import Path


class ExitCode(enum.IntEnum):
    OK = 0
    SKILL_UNREADABLE = 3


def skill_text(skill_dir: Path) -> str:
    """SKILL.md without its frontmatter, plus every entry SOP under sops/: only steps name another skill."""
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    texts = [re.sub(r"\A---\n.*?\n---\n", "", skill_md, flags=re.S)]
    texts += [path.read_text(encoding="utf-8") for path in sorted((skill_dir / "sops").glob("*.md"))]
    return "\n".join(texts)


def skills_root(skill_dir: Path) -> Path:
    """The skills folder of the outermost facade above skill_dir, so nested skills meet their facade but never another project's skills."""
    root = skill_dir.parent
    while (root.parent / "SKILL.md").is_file() and root.parent.parent.name == "skills":
        root = root.parent.parent
    return root


def mentions(text: str, skill_name: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_-]){re.escape(skill_name)}(?![A-Za-z0-9_-])", text) is not None


def capped(names: list[str], limit: int) -> str:
    if not names:
        return "無"
    shown = "、".join(names[:limit])
    if len(names) > limit:
        shown += f"（另有 {len(names) - limit} 個未列出；需要時用 --max-names 調高）"
    return shown


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("skill_dirs", nargs="+", type=Path, help="要列出點名關係的 skill 資料夾；資料夾中須有 SKILL.md")
    parser.add_argument("--max-names", type=int, default=20, help="每一行最多列出幾個 skill")
    args = parser.parse_args()

    texts = {}
    for skill_dir in args.skill_dirs:
        try:
            texts[skill_dir] = skill_text(skill_dir)
        except (OSError, UnicodeDecodeError) as error:
            reason = error.strerror if isinstance(error, OSError) else "不是 UTF-8"
            print(f"{skill_dir}: 讀不到 SKILL.md（{reason}）", file=sys.stderr)
            return ExitCode.SKILL_UNREADABLE

    for skill_dir, text in texts.items():
        name = skill_dir.resolve().name
        siblings = {}
        for skill_md in sorted(skills_root(skill_dir.resolve()).rglob("SKILL.md")):
            sibling = skill_md.parent
            if sibling.name == name:
                continue
            try:
                siblings[sibling.name] = skill_text(sibling)
            except (OSError, UnicodeDecodeError) as error:
                reason = error.strerror if isinstance(error, OSError) else "不是 UTF-8"
                print(f"{sibling}: 讀不到，略過（{reason}）", file=sys.stderr)
        calls = [other for other in siblings if mentions(text, other)]
        callers = [other for other, other_text in siblings.items() if mentions(other_text, name)]
        print(f"{name}: 點名的 skill：{capped(calls, args.max_names)}")
        print(f"{name}: 被點名：{capped(callers, args.max_names)}")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
