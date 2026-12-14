"""Replay the same regression test before the fix and the full suite after it."""
from pathlib import Path
from shutil import copyfile
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REGRESSION = "DiscountTest.test_equal_shares_use_sku_as_tiebreaker"


def execute(source, *tests):
    with TemporaryDirectory() as directory:
        sandbox = Path(directory)
        copyfile(HERE / source, sandbox / "discount.py")
        copyfile(HERE / "test_discount.py", sandbox / "test_discount.py")
        return run(
            [executable, "-B", "test_discount.py", "-v", *tests],
            cwd=sandbox,
            capture_output=True,
            text=True,
            timeout=15,
        )


def main():
    before = execute("before.py", REGRESSION)
    print(before.stderr, end="")
    expected = "AssertionError: 99 != 100 : discount conservation regression"
    if before.returncode != 1 or expected not in before.stderr.splitlines():
        raise SystemExit("RED did not fail for the expected business assertion.")
    print("RED confirmed: baseline only allocates 99 of the 100 minor units.", flush=True)

    after = execute("discount.py")
    print(after.stderr, end="")
    if after.returncode != 0:
        raise SystemExit("GREEN did not pass.")
    print("GREEN confirmed: same regression and full suite pass.")


if __name__ == "__main__":
    main()
