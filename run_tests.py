import sys
from pathlib import Path
import tempfile
from test_actioneer import test_dry_run, test_continue_on_error


def run():
    failures = 0
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        try:
            test_dry_run(tmp)
            print("test_dry_run passed")
        except Exception as e:
            print("test_dry_run failed:", e)
            failures += 1
        try:
            test_continue_on_error(tmp)
            print("test_continue_on_error passed")
        except Exception as e:
            print("test_continue_on_error failed:", e)
            failures += 1
    if failures:
        print(f"{failures} failures")
        sys.exit(1)
    print("All tests passed")


if __name__ == '__main__':
    run()
