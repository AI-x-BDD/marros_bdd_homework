# /// script
# requires-python = ">=3.10"
# ///
"""替推送前的壓縮，照確認的分組把還沒推的 commit 壓縮好，並確認內容和壓縮前一模一樣。

每個 --group 是一個壓縮後的 commit：逗號分隔要併在一起的舊 commit，第一個留下、其餘併進它；
後面可以接 =訊息檔，用那份檔案當壓縮後的 commit 訊息，沒接就沿用第一個 commit 的訊息。
--group 的順序就是壓縮後的順序，每個還沒推的 commit 都要剛好出現一次。

成功時印出壓縮後的 commit 和備份分支的名稱。結束碼 0 是壓縮好了或不必壓縮、1 是分組不對、
有衝突或內容和備份不同（已還原）、2 是不在 git repo、沒有上游分支或工作目錄有未提交的改動。
"""
import argparse
import datetime
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


def git(*args: str, check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], capture_output=True, text=True, env=env)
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


def main() -> int:
    # Internal mode: git calls this script as its sequence editor to swap in the prepared todo list.
    if len(sys.argv) == 4 and sys.argv[1] == "--write-todo":
        shutil.copyfile(sys.argv[2], sys.argv[3])
        return 0

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--group", action="append", required=True, help="SHA[,SHA...][=訊息檔]，依壓縮後的順序重複給")
    parser.add_argument("--base", default="@{upstream}", help="已經推上去的那一點，預設是目前分支的上游")
    parser.add_argument("--max-commits", type=int, default=30, help="最多列出幾個壓縮後的 commit")
    args = parser.parse_args()

    try:
        base = git("rev-parse", "--verify", args.base).stdout.strip()
        if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
            print("工作目錄有未提交的改動，先提交或收起來再壓縮", file=sys.stderr)
            return 2
        unpushed = git("rev-list", "--reverse", f"{base}..HEAD").stdout.split()
        if git("rev-list", "--merges", f"{base}..HEAD").stdout.strip():
            print("還沒推的 commit 裡有合併 commit，這支腳本不處理", file=sys.stderr)
            return 2
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    groups = []
    seen = []
    try:
        for text in args.group:
            names, message = parse_group(text)
            shas = [git("rev-parse", "--verify", f"{name}^{{commit}}").stdout.strip() for name in names]
            if message and not message.is_file():
                raise ValueError(f"找不到訊息檔 {message}")
            groups.append((shas, message))
            seen += shas
    except (RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    outside = [sha[:10] for sha in seen if sha not in unpushed]
    twice = sorted({sha[:10] for sha in seen if seen.count(sha) > 1})
    missing = [sha[:10] for sha in unpushed if sha not in seen]
    for label, shas in (("不在還沒推的範圍裡（已推過的不能動）", outside), ("出現不只一次", twice), ("沒有分進任何一組", missing)):
        if shas:
            print(f"分組不對：{'、'.join(shas)} {label}", file=sys.stderr)
    if outside or twice or missing:
        return 1

    if seen == unpushed and all(len(shas) == 1 and message is None for shas, message in groups):
        print("每個 commit 各自一組、順序和訊息都沒變，不必壓縮")
        return 0

    backup = "backup/squash-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    git("branch", backup, "HEAD")
    todo_lines = []
    for shas, message in groups:
        todo_lines.append(f"pick {shas[0]}")
        todo_lines += [f"fixup {sha}" for sha in shas[1:]]
        if message:
            todo_lines.append(f"exec git commit --amend --quiet --file={shlex.quote(str(message))}")
    todo = Path(git("rev-parse", "--git-dir").stdout.strip()).resolve() / "squash-todo"
    todo.write_text("\n".join(todo_lines) + "\n", encoding="utf-8")
    editor = " ".join(shlex.quote(part) for part in (sys.executable, str(Path(__file__).resolve()), "--write-todo", str(todo)))
    env = {**os.environ, "GIT_SEQUENCE_EDITOR": editor, "GIT_EDITOR": "true"}
    rebase = git("rebase", "--interactive", base, check=False, env=env)
    todo.unlink(missing_ok=True)
    if rebase.returncode != 0:
        git("rebase", "--abort", check=False)
        restore(backup)
        reasons = [line for line in (rebase.stdout + rebase.stderr).splitlines() if line.startswith(("CONFLICT", "Could not apply", "error:"))]
        print("壓縮時衝突，已還原成壓縮前的 commit：" + "；".join(reasons[:5]), file=sys.stderr)
        return 1
    if git("diff", "--quiet", backup, "HEAD", check=False).returncode != 0:
        restore(backup)
        print("壓縮後的內容和壓縮前不同，已還原成壓縮前的 commit", file=sys.stderr)
        return 1

    squashed = git("log", "--reverse", "--format=%h %s", f"{base}..HEAD").stdout.splitlines()
    for line in squashed[: args.max_commits]:
        print(line)
    if len(squashed) > args.max_commits:
        print(f"另有 {len(squashed) - args.max_commits} 個 commit 未列出；需要時用 --max-commits 調高")
    print(f"備份分支：{backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
