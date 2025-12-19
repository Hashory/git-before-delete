# git-before-delete

A safety tool to check the status of a git repository before deletion.
It ensures that you don't accidentally delete a directory that has uncommitted changes or unpushed commits.

## Features

- **Verify Git Repository**: Checks if the target path is a valid git repository.
- **Check Uncommitted Changes**: Detects if there are any modified, staged, or untracked files.
- **Check Unpushed Commits**: Iterates through all local branches and verifies if they have been pushed to their upstream remote.

## Installation

You can install this tool using `uv`.

```bash
# Install as a tool from GitHub
uv tool install git+https://github.com/hashory/git-before-delete.git
```

Or install from source:

```bash
uv tool install .
```

## Usage

Run the command followed by the path of the repository you want to check.

```bash
# Check the current directory
git-before-delete

# Check a specific directory
git-before-delete /path/to/my-repo
```

### Exit Codes

- `0`: Safe to delete (Clean repo, all commits pushed).
- `1`: Unsafe to delete (Not a repo, uncommitted changes, or unpushed commits).

## Development

### Prerequisites

- Python 3.10+
- `uv` package manager

### Running Tests

This project uses `pytest` for testing.

```bash
uv run pytest
```

### Code Quality

Format and lint code using `ruff`.

```bash
uv run ruff format .
uv run ruff check --fix .
```

### Sample Data Generation

You can generate sample git repositories (dirty, clean, unpushed) for manual testing.

```bash
uv run tests/generate_sample.py
```
This will create a `sample_data` directory with various repository states.
