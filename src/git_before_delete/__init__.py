import sys
import os
import subprocess
from pathlib import Path


def run_git_command(command, cwd):
    """Run a git command and return the output."""
    try:
        result = subprocess.run(
            ["git"] + command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        # Pass the error up
        raise e


def check_is_git_repo(path):
    """Check if the given path is a git repository."""
    try:
        # rev-parse --is-inside-work-tree is a reliable way to check
        run_git_command(["rev-parse", "--is-inside-work-tree"], cwd=path)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        # git command not found
        print(
            "Error: 'git' command not found. Please ensure git is installed and in your PATH."
        )
        sys.exit(1)


def check_uncommitted_changes(path):
    """Check for uncommitted changes."""
    status_output = run_git_command(["status", "--porcelain"], cwd=path)
    if status_output:
        print(f"[{path}] has uncommitted changes:")
        print(status_output)
        return False
    return True


def check_unpushed_commits(path):
    """Check for unpushed commits on all branches."""
    # Get list of local branches
    try:
        branches_output = run_git_command(
            ["for-each-ref", "--format=%(refname:short)", "refs/heads/"], cwd=path
        )
        branches = branches_output.splitlines()
    except subprocess.CalledProcessError:
        print(f"[{path}] Failed to list branches.")
        return False

    all_pushed = True
    for branch in branches:
        try:
            # Check if branch has an upstream
            upstream = run_git_command(
                ["rev-parse", "--abbrev-ref", f"{branch}@{{u}}"], cwd=path
            )
        except subprocess.CalledProcessError:
            print(f"[{path}] Branch '{branch}' has no upstream configured.")
            all_pushed = False
            continue

        # Check for unpushed commits: origin/branch..branch
        try:
            unpushed = run_git_command(
                ["log", f"{upstream}..{branch}", "--oneline"], cwd=path
            )
            if unpushed:
                print(f"[{path}] Branch '{branch}' has unpushed commits:")
                print(unpushed)
                all_pushed = False
        except subprocess.CalledProcessError as e:
            # Could happen if upstream doesn't exist remotely or other issues
            print(
                f"[{path}] Failed to check commits for '{branch}': {e.stderr.strip()}"
            )
            all_pushed = False

    return all_pushed


def main():
    # Argument handling
    args = sys.argv[1:]
    if len(args) == 0:
        target_path = Path.cwd()
    elif len(args) == 1:
        target_path = Path(args[0]).resolve()
    else:
        print("Usage: git-before-delete [target_path]")
        sys.exit(1)

    if not target_path.exists():
        print(f"Error: Target path '{target_path}' does not exist.")
        sys.exit(1)

    if not target_path.is_dir():
        print(f"Error: Target path '{target_path}' is not a directory.")
        sys.exit(1)

    print(f"Checking git status for: {target_path}")

    # 1. Check if it is a git repo
    if not check_is_git_repo(target_path):
        print(f"Error: '{target_path}' is not a git repository.")
        sys.exit(1)

    # 2. Check uncommitted changes
    if not check_uncommitted_changes(target_path):
        sys.exit(1)

    # 3. Check unpushed commits
    if not check_unpushed_commits(target_path):
        sys.exit(1)

    print(
        f"✅ Safe to delete: {target_path} (No uncommitted changes, all local commits pushed)"
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
