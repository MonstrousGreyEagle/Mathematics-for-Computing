"""Interactive menu for the Part B checkpoint and Lamé experiment."""

from __future__ import annotations

import csv
import math
import random
import sys
from pathlib import Path


# Allow direct execution without an editable install.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    from experiments.lame_steps import run as run_lame
except ModuleNotFoundError:
    from lame_steps import run as run_lame

from cnbu_alg.errors import NotInvertibleError
from cnbu_alg.euclid import egcd, inverse, steps


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part B
Euclid, extended Euclid, modular inverses, and the Lamé experiment

1) B.2 checkpoint
2) B.3 Lamé experiment
3) Deterministic random Euclid/inverse tests (seed 3)
4) Custom Euclidean-pair test
0) Quit
"""


def _print_checkpoint() -> None:
    """Print the B.2 checkpoint values."""
    first = str(egcd(252, 198)).replace("-", "−")
    second = str(egcd(101, 23)).replace("-", "−")
    inverse_value = inverse(23, 101)
    try:
        inverse(2, 8)
    except NotInvertibleError as error:
        if "gcd(2, 8) = 2" not in str(error):
            raise
        noninvertible = "inverse(2,8) raises NotInvertibleError mentioning gcd = 2"
    else:
        raise RuntimeError("inverse(2,8) did not raise NotInvertibleError")

    print(
        f"egcd(252,198) = {first}; "
        f"egcd(101,23) = {second}; "
        f"inverse(23,101) = {inverse_value};"
    )
    print(f"{noninvertible}; steps(34,21) = {steps(34, 21)}.")


def _reference_steps(a: int, b: int) -> int:
    """Count Euclidean divisions independently of ``cnbu_alg.euclid.steps``."""
    a, b = abs(a), abs(b)
    count = 0
    while b:
        a, b = b, a % b
        count += 1
    return count


def _run_random_tests(count: int = 1000, seed: int = 3) -> None:
    """Run reproducible Euclid, step-count, and inverse checks and save rows."""
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    bezout_failures = 0
    step_failures = 0
    inverse_failures = 0

    for trial in range(count):
        a = rng.randint(-10_000, 10_000)
        b = rng.randint(-10_000, 10_000)
        g, x, y = egcd(a, b)
        expected_gcd = math.gcd(a, b)
        bezout_ok = g == expected_gcd and a * x + b * y == g
        observed_steps = steps(a, b)
        expected_steps = _reference_steps(a, b)
        steps_ok = observed_steps == expected_steps

        modulus = rng.randint(2, 1_000)
        inverse_input = rng.randint(-10_000, 10_000)
        inverse_exists = math.gcd(inverse_input, modulus) == 1
        inverse_value: int | None = None
        try:
            inverse_value = inverse(inverse_input, modulus)
            inverse_ok = (
                inverse_exists
                and 0 <= inverse_value < modulus
                and (inverse_input * inverse_value) % modulus == 1
            )
        except NotInvertibleError:
            inverse_ok = not inverse_exists
        except Exception:
            inverse_ok = False

        bezout_failures += not bezout_ok
        step_failures += not steps_ok
        inverse_failures += not inverse_ok
        rows.append({
            "trial": trial,
            "a": a,
            "b": b,
            "gcd": g,
            "x": x,
            "y": y,
            "bezout_ok": bezout_ok,
            "steps": observed_steps,
            "inverse_input": inverse_input,
            "modulus": modulus,
            "inverse_exists": inverse_exists,
            "inverse_value": inverse_value,
            "inverse_ok": inverse_ok,
        })

    csv_path = (ROOT / "data" / "lab_b_random.csv").resolve()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Random Euclid tests (seed={seed}, trials={count})")
    print(f"Bézout failures: {bezout_failures}")
    print(f"Step-count failures: {step_failures}")
    print(f"Inverse failures: {inverse_failures}")
    print(f"Random test data written to: {csv_path}")


def _run_custom_test() -> None:
    """Read one Euclidean pair and print its gcd certificate and step count."""
    raw = input("Enter two integers a b: ").split()
    if len(raw) != 2:
        print("Enter exactly two integers: a b.")
        return
    try:
        a, b = (int(value) for value in raw)
    except ValueError:
        print("Enter integers only.")
        return

    g, x, y = egcd(a, b)
    print(f"egcd({a},{b}) = ({g}, {x}, {y})")
    print(f"Bézout check: {a}*({x}) + {b}*({y}) = {a * x + b * y}")
    print(f"Euclidean division steps: {steps(a, b)}")


def main() -> None:
    """Run the Part B menu until Quit.

    Pre: Standard input and output are available.
    Post: Dispatches selected Part B checkpoints and experiments.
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
            run_lame()
        elif choice == "3":
            _run_random_tests()
        elif choice == "4":
            _run_custom_test()
        else:
            print("Choose a number from 0 to 4.")


if __name__ == "__main__":
    main()
