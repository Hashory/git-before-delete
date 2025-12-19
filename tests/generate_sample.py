import shutil
import subprocess
from pathlib import Path


def run_git(cwd, args):
    subprocess.run(["git"] + args, cwd=cwd, check=True, capture_output=True)


def create_sample_repos():
    base = Path("sample_data").resolve()
    if base.exists():
        shutil.rmtree(base)
    base.mkdir()

    print(f"Creating sample data in {base} ...")

    # 1. Dirty Repo
    dirty = base / "dirty_repo"
    dirty.mkdir()
    run_git(dirty, ["init"])
    (dirty / "README.md").write_text("# Dirty Repo")
    run_git(dirty, ["add", "."])
    run_git(dirty, ["commit", "-m", "Initial commit"])
    (dirty / "changes.txt").write_text("Uncommitted changes")
    print(f"Created: {dirty}")

    # 2. Unpushed Commits (simulated with local upstream)
    # We need a 'remote' to push to first, then add more commits.
    remote_dir = base / "remote_origin.git"
    remote_dir.mkdir()
    run_git(remote_dir, ["init", "--bare"])

    unpushed = base / "unpushed_repo"
    unpushed.mkdir()
    run_git(unpushed, ["init"])
    (unpushed / "README.md").write_text("# Unpushed Repo")
    run_git(unpushed, ["add", "."])
    run_git(unpushed, ["commit", "-m", "Initial commit"])
    run_git(unpushed, ["remote", "add", "origin", str(remote_dir)])
    run_git(
        unpushed, ["push", "-u", "origin", "master"]
    )  # or main depending on git config

    # Make new commit
    (unpushed / "new_feature.txt").write_text("Feature")
    run_git(unpushed, ["add", "."])
    run_git(unpushed, ["commit", "-m", "Unpushed commit"])
    print(f"Created: {unpushed}")

    # 3. Safe Repo
    safe = base / "safe_repo"
    safe.mkdir()
    run_git(safe, ["init"])
    (safe / "README.md").write_text("# Safe Repo")
    run_git(safe, ["add", "."])
    run_git(safe, ["commit", "-m", "Initial commit"])
    # Needs upstream to be considered fully 'safe' by our strict check?
    # The current logic checks: if check_unpushed_commits called:
    #   if branch has no upstream -> "Branch ... has no upstream" -> all_pushed = False.
    # So a local-only repo is considered 'unsafe' to delete because it's not backed up?
    # Or should we create a remote for it too? Let's create a remote.

    remote_safe = base / "remote_safe.git"
    remote_safe.mkdir()
    run_git(remote_safe, ["init", "--bare"])

    run_git(safe, ["remote", "add", "origin", str(remote_safe)])
    run_git(safe, ["push", "-u", "origin", "master"])
    print(f"Created: {safe}")

    print("\nDone. You can test 'git-before-delete' on these folders.")


if __name__ == "__main__":
    create_sample_repos()
