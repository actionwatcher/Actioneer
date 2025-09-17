import json
import sys
from io import StringIO
from pathlib import Path
import shutil

from actioneer import main


def write_task(tmpdir: Path, data: dict) -> str:
    tmpdir.mkdir(parents=True, exist_ok=True)
    p = tmpdir / (data.get("name", "task") + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return str(p)


def capture_run(argv):
    old_out, old_err = sys.stdout, sys.stderr
    try:
        sys.stdout = StringIO()
        sys.stderr = StringIO()
        rc = main(argv)
        return rc, sys.stdout.getvalue(), sys.stderr.getvalue()
    finally:
        sys.stdout, sys.stderr = old_out, old_err


def test_dry_run(tmp_path):
    t1 = write_task(tmp_path, {"name": "t1", "command": "echo", "args": ["hello"]})
    rc, out, err = capture_run(["--dry-run", t1])
    assert rc == 0
    assert "echo hello" in out


def test_continue_on_error(tmp_path):
    t1 = write_task(tmp_path, {"name": "bad", "command": sys.executable, "args": ["-c", "import sys; sys.exit(2)"]})
    t2 = write_task(tmp_path, {"name": "ok", "command": "echo", "args": ["done"]})
    rc, out, err = capture_run(["--continue-on-error", t1, t2])
    # return code 3 indicates there was a failure but continued
    assert rc == 3
    assert "done" in out
