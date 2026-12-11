# /// script
# requires-python = ">=3.10"
# ///
"""替推送前的壓縮：檢查分組，或照確認的分組把還沒推的 commit 壓縮好，並確認內容和壓縮前一模一樣。

每個 --group 是一個壓縮後的 commit：逗號分隔要併在一起的舊 commit，第一個留下、其餘併進它；
後面可以接 =訊息檔，用那份檔案當壓縮後的 commit 訊息，沒接就沿用第一個 commit 的訊息。
把每組的 commit 依 --group 的順序接起來，要和還沒推的 commit 原本的順序一模一樣：
每組是原本順序裡相鄰的 commit，每個還沒推的 commit 剛好出現一次。

加 --check 只檢查分組，通過時印出「分組檢查通過」：不動分支、HEAD、工作目錄和 refs，
不要求工作目錄乾淨，=訊息檔也不檢查。
不加是正式壓縮：做同樣的檢查後建備份分支、跑 rebase，成功時印出壓縮後的 commit 和備份分支的名稱；
失敗時已還原成壓縮前的 commit。
"""
import argparse
import datetime
import enum
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


class ExitCode(enum.IntEnum):
    OK = 0
    BASE_NOT_FOUND = 3
    DIRTY_WORKTREE = 4
    MERGE_COMMIT = 5
    BAD_GROUPS = 6
    MESSAGE_FILE_NOT_FOUND = 7
    REBASE_FAILED = 8
    CONTENT_CHANGED = 9


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}：{result.stderr.strip()}")
    return result


def restore(backup: str) -> None:
    """Put HEAD back on the backup and drop it; the worktree was clean before squashing."""
    git("reset", "--hard", backup)
    git("branch", "-D", backup)


def parse_group(text: str) -> tuple[list[str], Path | None]:
    commits, _, message = text.partition("=")
    names = [name.strip() for name in commits.split(",") if name.strip()]
    if not names:
        raise ValueError(f"--group {text!r} 沒有 commit")
    return names, (Path(message).resolve() if message else None)


def listed(shas: list[str], limit: int) -> str:
    """Join shortened SHAs, at most limit of them, and say how many were left out."""
    text = "、".join(sha[:10] for sha in shas[:limit])
    if len(shas) > limit:
        text += f"（另有 {len(shas) - limit} 個未列出；需要時用 --max-commits 調高）"
    return text


def group_problems(seen: list[str], unpushed: list[str], limit: int) -> list[str]:
    """Compare the grouped commits with the unpushed ones; empty when the groups keep every commit in its original place."""
    outside = [sha for sha in seen if sha not in unpushed]
    twice = list(dict.fromkeys(sha for sha in seen if seen.count(sha) > 1))
    missing = [sha for sha in unpushed if sha not in seen]
    labels = (("不在還沒推的範圍裡（已推過的不能動）", outside), ("出現不只一次", twice), ("沒有分進任何一組", missing))
    problems = [f"{listed(shas, limit)} {label}" for label, shas in labels if shas]
    if problems:
        return problems
    # Same commits, each once: the first position that differs is where a group moved a commit.
    for grouped, original in zip(seen, unpushed):
        if grouped != original:
            return [f"{grouped[:10]} 排在 {original[:10]} 前面；每組的 commit 要相鄰，組和組照原本的順序排"]
    return []


def build_todo(groups: list[tuple[list[str], Path | None]]) -> list[str]:
    """Turn the groups into a rebase todo: pick the first commit, fixup the rest, then amend the message if the group has one."""
    lines = []
    for shas, message in groups:
        lines.append(f"pick {shas[0]}")
        lines += [f"fixup {sha}" for sha in shas[1:]]
        if message:
            lines.append(f"exec git commit --amend --quiet --file={shlex.quote(str(message))}")
    return lines


def run_rebase(base: str, todo_lines: list[str], todo: Path) -> subprocess.CompletedProcess:
    """Run an interactive rebase onto base that follows todo_lines, then delete the todo file.

    stderr is merged into stdout so a failure can be reprinted in the order git and the hooks wrote it.
    """
    todo.write_text("\n".join(todo_lines) + "\n", encoding="utf-8")
    editor = " ".join(shlex.quote(part) for part in (sys.executable, str(Path(__file__).resolve()), "--write-todo", str(todo)))
    env = {**os.environ, "GIT_SEQUENCE_EDITOR": editor, "GIT_EDITOR": "true"}
    try:
        return subprocess.run(
            ["git", "rebase", "--interactive", base],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=env,
        )
    finally:
        todo.unlink(missing_ok=True)


def main() -> ExitCode:
    # Internal mode: git calls this script as its sequence editor to swap in the prepared todo list.
    if len(sys.argv) == 4 and sys.argv[1] == "--write-todo":
        shutil.copyfile(sys.argv[2], sys.argv[3])
        return ExitCode.OK

    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="結束碼：\n" + "\n".join(f"  {code.value} {code.name}" for code in ExitCode),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--group", action="append", required=True, help="SHA[,SHA...][=訊息檔]，依壓縮後的順序重複給")
    parser.add_argument("--base", default="@{upstream}", help="已經推上去的那一點，預設是目前分支的上游")
    parser.add_argument("--check", action="store_true", help="只檢查分組，不動分支和工作目錄；=訊息檔不檢查")
    parser.add_argument("--max-commits", type=int, default=30, help="每份 commit 清單最多列出幾個")
    parser.add_argument("--max-rebase-lines", type=int, default=40, help="rebase 沒跑完時，最多轉印幾行它的輸出")
    args = parser.parse_args()

    try:
        base = git("rev-parse", "--verify", args.base).stdout.strip()
        head = git("rev-parse", "--verify", "HEAD").stdout.strip()
    except RuntimeError as error:
        print(f"解析不出 base 或 HEAD：{error}", file=sys.stderr)
        return ExitCode.BASE_NOT_FOUND
    merges = git("rev-list", "--reverse", "--merges", f"{base}..{head}").stdout.split()
    if merges:
        print(f"還沒推的 commit 裡有合併 commit {listed(merges, args.max_commits)}，這支腳本不處理", file=sys.stderr)
        return ExitCode.MERGE_COMMIT
    unpushed = git("rev-list", "--reverse", f"{base}..{head}").stdout.split()

    groups = []
    seen = []
    try:
        for text in args.group:
            names, message = parse_group(text)
            shas = [git("rev-parse", "--verify", f"{name}^{{commit}}").stdout.strip() for name in names]
            groups.append((shas, message))
            seen += shas
    except (RuntimeError, ValueError) as error:
        print(f"分組不對：{error}", file=sys.stderr)
        return ExitCode.BAD_GROUPS
    problems = group_problems(seen, unpushed, args.max_commits)
    for problem in problems:
        print(f"分組不對：{problem}", file=sys.stderr)
    if problems:
        return ExitCode.BAD_GROUPS
    if args.check:
        print("分組檢查通過")
        return ExitCode.OK

    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        print("工作目錄有未提交的改動，先提交或收起來再壓縮", file=sys.stderr)
        return ExitCode.DIRTY_WORKTREE
    lost = [message for _, message in groups if message and not message.is_file()]
    for message in lost:
        print(f"找不到訊息檔 {message}", file=sys.stderr)
    if lost:
        return ExitCode.MESSAGE_FILE_NOT_FOUND
    if all(len(shas) == 1 and message is None for shas, message in groups):
        print("每個 commit 各自一組、訊息都沒變，不必壓縮")
        return ExitCode.OK

    backup = "backup/squash-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    git("branch", backup, head)
    todo = Path(git("rev-parse", "--git-dir").stdout.strip()).resolve() / "squash-todo"
    rebase = run_rebase(base, build_todo(groups), todo)
    if rebase.returncode != 0:
        git("rebase", "--abort", check=False)
        restore(backup)
        output = rebase.stdout.splitlines()
        print("rebase 沒跑完，已 abort、還原成壓縮前的 commit，並刪掉備份分支；rebase 的輸出如下：", file=sys.stderr)
        for line in output[: args.max_rebase_lines]:
            print(line, file=sys.stderr)
        if len(output) > args.max_rebase_lines:
            print(f"另有 {len(output) - args.max_rebase_lines} 行未列出；需要時用 --max-rebase-lines 調高", file=sys.stderr)
        return ExitCode.REBASE_FAILED
    if git("diff", "--quiet", backup, "HEAD", check=False).returncode != 0:
        restore(backup)
        print("壓縮後的內容和壓縮前不同，已還原成壓縮前的 commit，並刪掉備份分支", file=sys.stderr)
        return ExitCode.CONTENT_CHANGED

    squashed = git("log", "--reverse", "--format=%h %s", f"{base}..HEAD").stdout.splitlines()
    for line in squashed[: args.max_commits]:
        print(line)
    if len(squashed) > args.max_commits:
        print(f"另有 {len(squashed) - args.max_commits} 個 commit 未列出；需要時用 --max-commits 調高")
    print(f"備份分支：{backup}")
    return ExitCode.OK


if __name__ == "__main__":
    code = main()
    if code != ExitCode.OK:
        print(f"結束碼 {code.value} {code.name}", file=sys.stderr)
    sys.exit(code)
