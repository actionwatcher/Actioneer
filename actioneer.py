"""Actioneer - task runner that accepts JSON files describing commands to run.

Each JSON file should contain an object with at least a `command` field
and optionally an `args` list. Example JSONs:

  { "command": "ls", "args": ["-l", "."] }
  { "command": "python", "args": ["script.py", "--input", "in", "--output", "out"] }

Usage:
  python actioneer.py [--dry-run] [--continue-on-error] task1.json task2.json ...

The script will execute each task in order. By default it stops on the first
non-zero exit code unless `--continue-on-error` is supplied.
"""

import argparse
import json
import shlex
import subprocess
import sys
from typing import Any, Dict, List, Optional


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run JSON-described tasks")
    parser.add_argument("tasks", nargs="+", help="List of JSON task files to run")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the commands that would be run without executing them",
    )
    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        help="Continue running the remaining tasks even if one fails",
    )
    return parser.parse_args(argv)


def load_task(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Task file {path!r} must contain a JSON object")
    if "command" not in data:
        raise ValueError(f"Task file {path!r} is missing required 'command' field")
    # Normalize args: can be a string or list
    args = data.get("args", [])
    if isinstance(args, str):
        # split the string like a shell would
        args = shlex.split(args)
    elif not isinstance(args, list):
        raise ValueError(f"'args' in {path!r} must be a list or string")
    return {"command": data["command"], "args": args}


def run_task(task: Dict[str, Any], dry_run: bool = False) -> int:
    cmd = [task["command"]] + list(task.get("args", []))
    # When printing, join with proper shell quoting for readability
    printable = " ".join(shlex.quote(p) for p in cmd)
    print(f"> {printable}")
    if dry_run:
        return 0
    # Use subprocess.run without shell for safety
    result = subprocess.run(cmd)
    return result.returncode


def main(argv: Optional[List[str]] = None) -> int:
    ns = parse_args(argv)
    overall_ok = True
    for path in ns.tasks:
        try:
            task = load_task(path)
        except Exception as e:
            print(f"Failed to load task {path}: {e}", file=sys.stderr)
            if not ns.continue_on_error:
                return 2
            overall_ok = False
            continue
        rc = run_task(task, dry_run=ns.dry_run)
        if rc != 0:
            print(f"Task {path} exited with code {rc}", file=sys.stderr)
            if not ns.continue_on_error:
                return rc
            overall_ok = False
    return 0 if overall_ok else 3


if __name__ == "__main__":
    sys.exit(main())
