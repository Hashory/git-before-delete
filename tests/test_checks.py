import pytest
import subprocess
from git_before_delete import (
    check_is_git_repo,
    check_uncommitted_changes,
    check_unpushed_commits,
)


# Helper to init git
def run_git(cwd, args):
    subprocess.run(["git"] + args, cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def temp_workspace(tmp_path):
    """Creates a temporary workspace that is cleaned up after test."""
    return tmp_path


def setup_repo(path):
    path.mkdir()
    run_git(path, ["init"])
    # config user for commit
    run_git(path, ["config", "user.email", "you@example.com"])
    run_git(path, ["config", "user.name", "Your Name"])
    (path / "foo.txt").write_text("initial")
    run_git(path, ["add", "."])
    run_git(path, ["commit", "-m", "initial"])
    return path


def test_check_is_git_repo_true(temp_workspace):
    repo = setup_repo(temp_workspace / "repo")
    assert check_is_git_repo(repo) is True


def test_check_is_git_repo_false(temp_workspace):
    no_git = temp_workspace / "no_git"
    no_git.mkdir()
    assert check_is_git_repo(no_git) is False


def test_check_uncommitted_changes_clean(temp_workspace):
    repo = setup_repo(temp_workspace / "clean")
    assert check_uncommitted_changes(repo) is True


def test_check_uncommitted_changes_dirty(temp_workspace):
    repo = setup_repo(temp_workspace / "dirty")
    (repo / "bar.txt").write_text("dirty")
    # Untracked file
    assert check_uncommitted_changes(repo) is False

    run_git(repo, ["add", "bar.txt"])
    # Staged file
    assert check_uncommitted_changes(repo) is False


def test_check_unpushed_commits_no_upstream(temp_workspace):
    # Local only repo, no upstream -> should fail/false
    repo = setup_repo(temp_workspace / "local_only")
    # check_unpushed_commits logic: if any branch has no upstream -> returns False
    assert check_unpushed_commits(repo) is False


def test_check_unpushed_commits_pushed(temp_workspace):
    # Setup remote
    remote = temp_workspace / "remote.git"
    remote.mkdir()
    run_git(remote, ["init", "--bare"])

    repo = setup_repo(temp_workspace / "repo")
    run_git(repo, ["remote", "add", "origin", str(remote)])
    run_git(repo, ["push", "-u", "origin", "master"])

    assert check_unpushed_commits(repo) is True


def test_check_unpushed_commits_ahead(temp_workspace):
    # Setup remote
    remote = temp_workspace / "remote.git"
    remote.mkdir()
    run_git(remote, ["init", "--bare"])

    repo = setup_repo(temp_workspace / "repo")
    run_git(repo, ["remote", "add", "origin", str(remote)])
    run_git(repo, ["push", "-u", "origin", "master"])

    # Add new commit
    (repo / "new.txt").write_text("new")
    run_git(repo, ["add", "."])
    run_git(repo, ["commit", "-m", "new feature"])

    assert check_unpushed_commits(repo) is False
