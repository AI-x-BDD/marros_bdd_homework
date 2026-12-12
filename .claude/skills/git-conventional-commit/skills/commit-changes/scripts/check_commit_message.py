# /// script
# requires-python = ">=3.10"
# ///
"""替提交、修正、撤回和檢查 commit 的格式檢查，找出 commit 訊息不合 Conventional Commits 1.0.0 結構、或 git 讀不到最後一段 trailer 的地方：每個問題印成一行「來源: 問題」。"""
import argparse
import enum
import re
import subprocess
import sys
from pathlib import Path

HEADER = re.compile(r"^(?P<type>[A-Za-z]+)(?:\((?P<scope>[^()\s][^()]*)\))?!?: \S")
FOOTER = re.compile(r"^(?:BREAKING CHANGE|[A-Za-z][A-Za-z0-9-]*)(?:: | #)\S")
SPACED_TOKEN = re.compile(r"^(?P<token>[A-Za-z][A-Za-z0-9-]*(?: [A-Za-z][A-Za-z0-9-]*)+)(?:: | #)\S")
BREAKING = re.compile(r"^breaking[ -]change(?:: | #)", re.IGNORECASE)
COLON_FOOTER = re.compile(r"^(?:BREAKING CHANGE|[A-Za-z][A-Za-z0-9-]*): \S")
# git reads a line as a trailer when its token has no spaces; an indented line continues the value above.
GIT_TRAILER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*: \S")
GIT_LINE = re.compile(r"^(?:[A-Za-z0-9][A-Za-z0-9-]*: |[ \t])")


class ExitCode(enum.IntEnum):
    OK = 0
    MESSAGE_UNREADABLE = 3
    BAD_MESSAGE = 4


class GitError(Exception):
    pass


def git(repo: Path, *args: str, stdin: str | None = None) -> str:
    try:
        result = subprocess.run(["git", "-C", str(repo), *args], input=stdin, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError as error:
        raise GitError("找不到 git 指令") from error
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git {' '.join(args)} 結束碼 {result.returncode}")
    return result.stdout


def cleaned_lines(text: str) -> list[str]:
    """The message as `git commit -F` stores it: trailing spaces, surrounding blank lines and repeated blank lines dropped."""
    lines: list[str] = []
    for line in (raw.rstrip() for raw in text.split("\n")):
        if line == "" and (not lines or lines[-1] == ""):
            continue
        lines.append(line)
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def paragraphs(lines: list[str]) -> list[list[str]]:
    found: list[list[str]] = [[]]
    for line in lines:
        if line == "":
            found.append([])
        else:
            found[-1].append(line)
    return [paragraph for paragraph in found if paragraph]


def is_footer_start(line: str) -> bool:
    return bool(FOOTER.match(line) or SPACED_TOKEN.match(line) or BREAKING.match(line))


def check_message(text: str, trailers: list[str], types: list[str]) -> list[str]:
    lines = cleaned_lines(text)
    if not lines:
        return ["訊息是空的"]
    problems = []
    header = HEADER.match(lines[0])
    if not header:
        problems.append(f"標頭不是 <type>[(<scope>)][!]: <description>：{lines[0]}")
    elif types and header["type"] not in types:
        problems.append(f"型別 {header['type']} 不在專案慣用的型別裡：{', '.join(types)}")
    if len(lines) > 1 and lines[1] != "":
        problems.append(f"標頭和下一段之間沒有空一行：{lines[1]}")
    if "\\n" in text:
        problems.append("訊息裡有字面上的 \\n，換行沒有存進去")

    rest = paragraphs(lines[1:])
    if not rest:
        return problems
    last = rest[-1]
    if not is_footer_start(last[0]):
        if len(last) > 1 and COLON_FOOTER.match(last[-1]):
            problems.append(f"footer 前面沒有空一行，和上面的 body 黏在一起：{last[-1]}")
        return problems

    footers = []
    for line in last:
        if BREAKING.match(line):
            if not line.startswith(("BREAKING CHANGE", "BREAKING-CHANGE")):
                problems.append(f"BREAKING CHANGE 要大寫：{line}")
            footers.append(line)
        elif (spaced := SPACED_TOKEN.match(line)) is not None:
            problems.append(f"footer 的 token「{spaced['token']}」有空白，要用 - 連起來：{line}")
            footers.append(line)
        elif FOOTER.match(line):
            footers.append(line)
    if any(GIT_TRAILER.match(line) for line in footers) and len(trailers) < len(footers):
        unknown = [line for line in last if not GIT_LINE.match(line)]
        problem = f"git 只讀得到最後一段 {len(footers)} 則 footer 裡的 {len(trailers)} 則"
        if unknown:
            problem += f"；它不認得的行：{' / '.join(unknown)}"
        problems.append(problem)
    return problems


def file_sources(repo: Path, paths: list[Path]) -> list[tuple[str, str, list[str]]]:
    sources = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as error:
            raise GitError(f"{path}: 讀不到訊息檔（{error.strerror}）") from error
        trailers = git(repo, "interpret-trailers", "--parse", stdin=text).splitlines()
        sources.append((str(path), text, [line for line in trailers if line.strip()]))
    return sources


def commit_sources(repo: Path, revs: list[str]) -> list[tuple[str, str, list[str]]]:
    commits: list[str] = []
    for rev in revs:
        if ".." in rev:
            commits += git(repo, "rev-list", "--reverse", "--no-merges", rev).split()
        else:
            commits.append(git(repo, "rev-parse", "--verify", f"{rev}^{{commit}}").strip())
    sources = []
    for sha in commits:
        text = git(repo, "log", "-1", "--format=%B", sha)
        trailers = git(repo, "log", "-1", "--format=%(trailers:only,unfold)", sha).splitlines()
        subject = text.split("\n", 1)[0]
        sources.append((f"{sha[:7]} {subject}", text, [line for line in trailers if line.strip()]))
    return sources


def main() -> ExitCode:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("message_files", type=Path, nargs="*", help="還沒提交的訊息檔")
    parser.add_argument("--rev", action="append", default=[], help="已提交的 commit 或範圍，例如 HEAD、main..HEAD；可以給好幾次")
    parser.add_argument("--types", default="", help="專案慣用的型別，用逗號隔開，照歷史的大小寫；給了才檢查型別")
    parser.add_argument("--repo", type=Path, default=Path("."), help="git repo 的資料夾")
    parser.add_argument("--max-problems", type=int, default=30, help="最多列出幾個問題")
    args = parser.parse_args()
    if not args.message_files and not args.rev:
        parser.error("至少給一個訊息檔，或一個 --rev")
    types = [name.strip() for name in args.types.split(",") if name.strip()]

    try:
        sources = file_sources(args.repo, args.message_files) + commit_sources(args.repo, args.rev)
    except GitError as error:
        print(error, file=sys.stderr)
        return ExitCode.MESSAGE_UNREADABLE

    problems = [f"{source}: {problem}" for source, text, trailers in sources for problem in check_message(text, trailers, types)]
    for problem in problems[: args.max_problems]:
        print(problem)
    if len(problems) > args.max_problems:
        print(f"另有 {len(problems) - args.max_problems} 個問題未列出；需要時用 --max-problems 調高")
    if not problems:
        print(f"檢查了 {len(sources)} 則訊息，都合格式")
    return ExitCode.BAD_MESSAGE if problems else ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
