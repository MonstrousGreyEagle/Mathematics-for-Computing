"""Interactive menu for the Part D checkpoint and trace experiment."""

from __future__ import annotations

import sys
import random
import csv
from pathlib import Path


# Allow direct execution without an editable install.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    from experiments.modexp_traces import run as run_traces
except ModuleNotFoundError:
    from modexp_traces import run as run_traces

from cnbu_alg.modexp import modpow_ladder, modpow_lr, modpow_rl


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part D
Fast modular exponentiation and operation traces

1) D.2 checkpoint
2) D.3 run modexp_traces.py
3) Deterministic random test suite (seed 3)
4) Custom modular-exponentiation test
0) Quit
"""


def _print_checkpoint() -> None:
    """Print the D checkpoint for 5**13 modulo 17."""
    values = {
        "right-to-left": modpow_rl(5, 13, 17),
        "left-to-right": modpow_lr(5, 13, 17),
        "Montgomery ladder": modpow_ladder(5, 13, 17),
    }
    print("D checkpoint: 5^13 mod 17 = 3")
    for algorithm, value in values.items():
        print(f"{algorithm}: {value}")


def _check_case(a: int, e: int, n: int) -> tuple[bool, dict[str, int]]:
    """Compare all three implementations with Python's built-in ``pow``."""
    expected = pow(a, e, n)
    values = {
        "right-to-left": modpow_rl(a, e, n),
        "left-to-right": modpow_lr(a, e, n),
        "Montgomery ladder": modpow_ladder(a, e, n),
        "built-in pow": expected,
    }
    return len(set(values.values())) == 1, values


def _run_random_tests(count: int = 2000, seed: int = 3) -> None:
    """Run a reproducible collection of modular-exponentiation test cases."""
    rng = random.Random(seed)
    failures: list[tuple[int, int, int, dict[str, int]]] = []
    rows: list[dict[str, int]] = []
    for _ in range(count):
        # Include zero exponents, negative bases, and modulus one in the suite.
        a = rng.randint(-10_000, 10_000)
        e = rng.randint(0, 1_000_000)
        n = rng.randint(1, 2_000)
        passed, values = _check_case(a, e, n)
        rows.append(
            {
                "a": a,
                "e": e,
                "n": n,
                "right_to_left_result": values["right-to-left"],
                "left_to_right_result": values["left-to-right"],
                "montgomery_ladder_result": values["Montgomery ladder"],
            }
        )
        if not passed:
            failures.append((a, e, n, values))

    csv_path = (ROOT / "data" / "lab_d_random.csv").resolve()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "a",
        "e",
        "n",
        "right_to_left_result",
        "left_to_right_result",
        "montgomery_ladder_result",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    passed_count = count - len(failures)
    print(f"Random test suite (seed={seed}): {passed_count}/{count} cases passed")
    print(f"CSV written: {csv_path}")
    if failures:
        print("Mismatches:")
        for a, e, n, values in failures[:5]:
            print(f"  a={a}, e={e}, n={n}: {values}")
        if len(failures) > 5:
            print(f"  ... and {len(failures) - 5} more")


def _run_custom_test() -> None:
    """Read one ``a e n`` case and compare every implementation."""
    raw = input("Enter base, exponent, and positive modulus (a e n): ").split()
    if len(raw) != 3:
        print("Enter exactly three integers: a e n.")
        return
    try:
        a, e, n = (int(value) for value in raw)
        passed, values = _check_case(a, e, n)
    except (ValueError, TypeError) as exc:
        print(f"Invalid test case: {exc}")
        return
    except Exception as exc:
        print(f"Test case failed: {exc}")
        return

    status = "PASS" if passed else "FAIL"
    print(f"Custom test {status}: {a}^{e} mod {n}")
    for algorithm, value in values.items():
        print(f"{algorithm}: {value}")


def main() -> None:
    """Run the Part D menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches modular-exponentiation checkpoints and experiments.
    Raises: ``EOFError`` if standard input closes before Quit.
    Cost: Depends on the selected menu actions.
    """
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        if choice == "1":
            _print_checkpoint()
        elif choice == "2":
            summary = run_traces()
            print(f"Trace experiment complete: {summary}")
        elif choice == "3":
            _run_random_tests()
        elif choice == "4":
            _run_custom_test()
        else:
            print("Choose a number from 0 to 4.")


if __name__ == "__main__":
    main()
