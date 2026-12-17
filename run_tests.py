"""Run the ten routine checks from any directory, without changing results/."""

from difflib import unified_diff
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parent
# Only the two small, deterministic tables need output capture. Other commands
# validate their own results and stream their progress to the terminal.
CHECKS = (
    (("-O", "-m", "unittest", "discover", "-v"), None),
    (("-m", "collatz.replay"), None),
    (("-m", "collatz.primitive"), None),
    (("-O", "-m", "collatz.narrow"), None),
    (("-O", "-m", "collatz.defects"), None),
    (("-O", "-m", "tests.audit_grid"), None),
    (("-O", "-m", "tests.audit_lattice"), None),
    (("-O", "-m", "tests.audit_differences"), None),
    (("-O", "-m", "collatz.collision", "--max-bits", "20"), "results/collision.txt"),
    (("-O", "-m", "collatz.increments", "--max-bits", "20"), "results/increments.txt"),
)


def run_check(args: tuple[str, ...], table: str | None) -> bool:
    result = subprocess.run(
        [sys.executable, "-B", *args],
        cwd=ROOT,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        stdout=subprocess.PIPE if table else None,
        encoding="utf-8",
    )
    if table:
        print(result.stdout, end="")
    if result.returncode:
        print(f"退出码 {result.returncode}", file=sys.stderr)
        return False
    if table:
        expected = (ROOT / table).read_text(encoding="utf-8").splitlines()
        actual = result.stdout.splitlines()
        if expected != actual:
            for line in unified_diff(expected, actual, table, "stdout", lineterm=""):
                print(line, file=sys.stderr)
            return False
        print(f"与 {table} 逐行一致。")
    return True


def main() -> int:
    print(f"冰雹猜想常规核验 · Python {sys.version.split()[0]}")
    failed = []
    for args, table in CHECKS:
        command = "python -B " + " ".join(args)
        print(f"\n---- {command} ----", flush=True)
        start = perf_counter()
        try:
            passed = run_check(args, table)
        except (OSError, UnicodeError) as error:
            print(error, file=sys.stderr)
            passed = False
        if not passed:
            failed.append(command)
        print(f"{'通过' if passed else '失败'} ({perf_counter() - start:.1f} s)", flush=True)
    if failed:
        print(f"\n{len(failed)} 项失败", *failed, sep="\n", file=sys.stderr)
        return 1
    print(f"\n全部 {len(CHECKS)} 项通过。")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
