"""Count solvable pairs and total solutions for Task C.3."""

from __future__ import annotations

import csv
import math
import random
import sys
from pathlib import Path


# Make direct execution (``python3 experiments/lab_c.py``) find
# the source-layout package without requiring an editable installation.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cnbu_alg.congruence import solve_linear


def count_solutions(n: int) -> tuple[int, int]:
    """Count solvable ``(a,b)`` pairs and solutions over ``Z_n``.

    Pre: ``n >= 1``.
    Post: Returns ``(number_of_solvable_pairs, total_number_of_solutions)``.
    Raises: ``ValueError`` if ``n < 1``.
    Cost: O(n**2 log n) using the linear-congruence solver.
    """
    if n < 1:
        raise ValueError("n must be positive")

    solvable_pairs = 0
    total_solutions = 0
    for a in range(n):
        for b in range(n):
            number = len(solve_linear(a, b, n))
            if number:
                solvable_pairs += 1
            total_solutions += number
    return solvable_pairs, total_solutions


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part C
Linear congruences and counting solutions

1) C.3 handout checkpoint (n = 12)
2) Count solutions for a custom positive n
3) Deterministic random solve_linear test (seed = 3)
0) Quit
"""


def _show_counts(n: int) -> None:
    """Print C.3 results in the same checkpoint style as the lab scripts."""
    solvable_pairs, total_solutions = count_solutions(n)
    print(f"\nC.3 counting solutions in Z_{n}")
    print(f"Solvable pairs: {solvable_pairs}")
    print(f"Total solutions: {total_solutions}")


def _show_checkpoint() -> None:
    """Print the three linear-congruence values exactly as listed in the PDF."""
    print(f"solve_linear(7,5,26) = {solve_linear(7, 5, 26)};")
    print(f"solve_linear(6,4,10) = {solve_linear(6, 4, 10)};")
    print(f"solve_linear(6,3,10) = {solve_linear(6, 3, 10)}.")
    _show_counts(12)


def _show_random_test(trials: int = 1000, max_n: int = 50) -> None:
    """Run a reproducible sample of congruences and print aggregate checks."""
    rng = random.Random(3)
    rows: list[dict[str, int | bool | str]] = []
    solvable_pairs = 0
    total_solutions = 0
    maximum_solutions = 0
    consistency_failures = 0

    for _ in range(trials):
        n = rng.randint(1, max_n)
        a = rng.randrange(n)
        b = rng.randrange(n)
        solutions = solve_linear(a, b, n)
        divisor = math.gcd(a, n)
        expected_solvable = b % divisor == 0
        actual_solvable = bool(solutions)
        valid = (
            actual_solvable == expected_solvable
            and (not solutions or len(solutions) == divisor)
            and not any((a * x - b) % n for x in solutions)
        )

        solvable_pairs += actual_solvable
        total_solutions += len(solutions)
        maximum_solutions = max(maximum_solutions, len(solutions))
        if not valid:
            consistency_failures += 1
        rows.append({
            "n": n,
            "a": a,
            "b": b,
            "result": str(solutions),
        })

    csv_path = ROOT / "data" / "lab_c_random.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nRandom solve_linear test (seed=3, trials={trials}, n=1..{max_n})")
    print(f"Solvable samples: {solvable_pairs}/{trials}")
    print(f"Total solutions: {total_solutions}")
    print(f"Maximum solutions in one sample: {maximum_solutions}")
    print(f"Consistency failures: {consistency_failures}")
    print(f"CSV written to {csv_path.resolve()}")


def main() -> None:
    """Run the Part C menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches selected Part C checkpoints and experiments.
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
            _show_checkpoint()
            continue
        if choice == "2":
            try:
                n = int(input("Enter a positive n: ").strip())
            except ValueError:
                print("Enter an integer.")
                continue
            if n < 1:
                print("n must be positive.")
                continue
            _show_counts(n)
            continue
        if choice == "3":
            _show_random_test()
            continue
        else:
            print("Choose a number from 0 to 3.")
            continue


if __name__ == "__main__":
    main()
