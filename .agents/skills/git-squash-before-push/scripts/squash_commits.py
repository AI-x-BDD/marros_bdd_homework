# /// script
# requires-python = ">=3.10"
# ///
"""替推送前的壓縮，照確認的分組把還沒推的 commit 壓縮好，並確認內容和壓縮前一模一樣。

每個 --group 是一個壓縮後的 commit：逗號分隔要併在一起的舊 commit，第一個留下、其餘併進它；
後面可以接 =訊息檔，用那份檔案當壓縮後的 commit 訊息，沒接就沿用第一個 commit 的訊息。
--group 的順序就是壓縮後的順序，每個還沒推的 commit 都要剛好出現一次。

加 --dry-run 是試跑：在暫存目錄的 worktree 照分組跑一次，原本的分支、HEAD、工作目錄和 refs 都不動，
不要求工作目錄乾淨，=訊息檔也不檢查、不使用。試跑通過時印出「試跑通過」。
不加是正式壓縮：成功時印出壓縮後的 commit 和備份分支的名稱。

結束碼 0 是試跑通過、壓縮好了或不必壓縮；1 是分組不對、有衝突（第一個原因是卡住的 commit，
正式壓縮已還原）或內容和壓縮前不同（正式壓縮已還原）；2 是不在 git repo、沒有上游分支、
還沒推的 commit 裡有合併 commit、正式壓縮時工作目錄有未提交的改動，或試跑時建不出 worktree。
"""
import argparse
import datetime
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def git(*args: str, check: bool = True, env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], capture_output=True, text=True, env=env, cwd=cwd)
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


def build_todo(groups: list[tuple[list[str], Path | None]]) -> list[str]:
    """把分組組成 rebase 的 todo：每組第一個 pick、其餘 fixup，有訊息檔的組再補一行改訊息。"""
    lines = []
    for shas, message in groups:
        lines.append(f"pick {shas[0]}")
        lines += [f"fixup {sha}" for sha in shas[1:]]
        if message:
            lines.append(f"exec git commit --amend --quiet --file={shlex.quote(str(message))}")
    return lines


def run_rebase(base: str, todo_lines: list[str], todo: Path, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """把 todo 寫進 todo 檔，在 cwd 裡照它跑互動式 rebase 到 base，跑完刪掉 todo 檔。"""
    todo.write_text("\n".join(todo_lines) + "\n", encoding="utf-8")
    editor = " ".join(shlex.quote(part) for part in (sys.executable, str(Path(__file__).resolve()), "--write-todo", str(todo)))
    env = {**os.environ, "GIT_SEQUENCE_EDITOR": editor, "GIT_EDITOR": "true"}
    try:
        return git("rebase", "--interactive", base, check=False, env=env, cwd=cwd)
    finally:
        todo.unlink(missing_ok=True)


def conflict_reasons(output: str, limit: int = 5) -> list[str]:
    """從 rebase 的 stdout 加 stderr 挑出衝突原因，最多 limit 行；卡住的 commit 排第一，接著是衝突的檔案和其他錯誤。"""
    # splitlines() also splits on "\r": stderr reads "Rebasing (1/3)\rerror: could not apply ...".
    reasons = [line.rstrip() for line in output.splitlines() if line.startswith(("CONFLICT", "Could not apply", "error:"))]
    stuck = next((line for line in reasons if line.startswith("error: could not apply ")), None)
    if stuck is None:
        return reasons[:limit]
    # "error: could not apply <sha>... <subject>"; git repeats it at the end as "Could not apply <sha>..." without the subject.
    sha = stuck.split()[4].rstrip(".")
    rest = [line for line in reasons if line != stuck and not line.startswith(f"Could not apply {sha}")]
    return [stuck, *rest][:limit]


def dry_run(base: str, head: str, todo_lines: list[str]) -> int:
    """在暫存目錄建一個指到 head 的 detached worktree，照 todo 試跑 rebase，不碰原本的分支和工作目錄。"""
    scratch = Path(tempfile.mkdtemp(prefix="squash-dry-run-"))
    worktree = scratch / "worktree"
    try:
        try:
            git("worktree", "add", "--detach", str(worktree), head)
        except RuntimeError as error:
            print(error, file=sys.stderr)
            return 2
        rebase = run_rebase(base, todo_lines, scratch / "squash-todo", cwd=worktree)
        if rebase.returncode != 0:
            git("rebase", "--abort", check=False, cwd=worktree)
            print("試跑時衝突：" + "；".join(conflict_reasons(rebase.stdout + rebase.stderr)), file=sys.stderr)
            return 1
        if git("diff", "--quiet", head, "HEAD", check=False, cwd=worktree).returncode != 0:
            print("試跑後的內容和壓縮前不同", file=sys.stderr)
            return 1
        print("試跑通過")
        return 0
    finally:
        git("worktree", "remove", "--force", str(worktree), check=False)
        shutil.rmtree(scratch, ignore_errors=True)


def main() -> int:
    # Internal mode: git calls this script as its sequence editor to swap in the prepared todo list.
    if len(sys.argv) == 4 and sys.argv[1] == "--write-todo":
        shutil.copyfile(sys.argv[2], sys.argv[3])
        return 0

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--group", action="append", required=True, help="SHA[,SHA...][=訊息檔]，依壓縮後的順序重複給")
    parser.add_argument("--base", default="@{upstream}", help="已經推上去的那一點，預設是目前分支的上游")
    parser.add_argument("--dry-run", action="store_true", help="只在暫存的 worktree 試跑，不動原本的分支；=訊息檔不檢查也不使用")
    parser.add_argument("--max-commits", type=int, default=30, help="最多列出幾個壓縮後的 commit")
    args = parser.parse_args()

    try:
        # Resolve both ends here: inside the detached dry-run worktree "@{upstream}" has no branch to follow.
        base = git("rev-parse", "--verify", args.base).stdout.strip()
        head = git("rev-parse", "--verify", "HEAD").stdout.strip()
        if not args.dry_run and git("status", "--porcelain", "--untracked-files=no").stdout.strip():
            print("工作目錄有未提交的改動，先提交或收起來再壓縮", file=sys.stderr)
            return 2
        unpushed = git("rev-list", "--reverse", f"{base}..{head}").stdout.split()
        if git("rev-list", "--merges", f"{base}..{head}").stdout.strip():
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
            if args.dry_run:
                message = None
            elif message and not message.is_file():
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
        print("試跑通過" if args.dry_run else "每個 commit 各自一組、順序和訊息都沒變，不必壓縮")
        return 0

    todo_lines = build_todo(groups)
    if args.dry_run:
        return dry_run(base, head, todo_lines)

    backup = "backup/squash-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    git("branch", backup, head)
    todo = Path(git("rev-parse", "--git-dir").stdout.strip()).resolve() / "squash-todo"
    rebase = run_rebase(base, todo_lines, todo)
    if rebase.returncode != 0:
        git("rebase", "--abort", check=False)
        restore(backup)
        print("壓縮時衝突，已還原成壓縮前的 commit：" + "；".join(conflict_reasons(rebase.stdout + rebase.stderr)), file=sys.stderr)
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
