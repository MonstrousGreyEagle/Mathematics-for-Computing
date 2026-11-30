"""Menu for the Part I overflow-checking and serial-number examples."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for path in (ROOT, SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cnbu_alg.apps.overflow import safe_check, vulnerable_check, wrap_add
from cnbu_alg.apps.serial import newer
from experiments._common import DATA, write_csv


def run_i1_experiment() -> list[dict[str, object]]:
    """Run I.1's overflow example and exhaustive false-accept count.

    Pre: The overflow helpers and writable data directory are available.
    Post: Returns lecture/enumeration rows and writes ``overflow_case.csv``.
    Raises: Propagates overflow-helper, CSV, and filesystem errors.
    Cost: O(65*256) checks for the exhaustive false-accept count.
    """
    h, payload = 40, 230
    wrapped = wrap_add(h, payload, 8)
    dangerous = sum(
        vulnerable_check(length, content) and length + content > 64
        for length in range(65)
        for content in range(256)
    )
    rows = [
        {
            "case": "lecture",
            "h": h,
            "p": payload,
            "wrapped_sum": wrapped,
            "vulnerable_accepts": vulnerable_check(h, payload),
            "safe_accepts": safe_check(h, payload),
            "dangerous_pairs": "",
        },
        {
            "case": "enumeration",
            "h": "",
            "p": "",
            "wrapped_sum": "",
            "vulnerable_accepts": "",
            "safe_accepts": "",
            "dangerous_pairs": dangerous,
        },
    ]
    write_csv(DATA / "overflow_case.csv", list(rows[0]), rows)
    return rows


def _run_i1() -> None:
    """Run the I.1 wrap-around example and exhaustive false-accept count."""
    rows = run_i1_experiment()
    lecture, enumeration = rows
    wrapped = wrap_add(40, 230, 8)
    print(f"I.1 checkpoint: (40 + 230) mod 256 = {wrapped}")
    print(f"Vulnerable check accepts: {lecture['vulnerable_accepts']}")
    print(f"Safe check accepts: {lecture['safe_accepts']}")
    print(f"Dangerous false accepts: {enumeration['dangerous_pairs']} (expected 2080)")


def _run_i2() -> None:
    """Demonstrate the I.2 serial-number cycle and half-range ambiguity.

    Pre: The I.2 ``newer`` helper is available.
    Post: Searches for and prints a three-value cycle and the incomparable-pair count in Z256.
    Raises: Propagates invalid-input errors from ``newer``; raises ``RuntimeError`` if no cycle exists.
    Cost: O(2**(3k)) worst case for cycle search plus O(2**(2k)) pair checks.
    """
    k = 8
    cycle = None
    modulus = 1 << k
    for a in range(modulus):
        for b in range(modulus):
            if b == a or not newer(a, b, k):
                continue
            for c in range(modulus):
                if c != a and c != b and newer(b, c, k) and newer(c, a, k):
                    cycle = (a, b, c)
                    break
            if cycle is not None:
                break
        if cycle is not None:
            break
    if cycle is None:
        raise RuntimeError("no three-value newer-than cycle found")

    a, b, c = cycle
    print(f"I.2 cycle found: {a} newer than {b}: {newer(a, b, k)}")
    print(f"                {b} newer than {c}: {newer(b, c, k)}")
    print(f"                {c} newer than {a}: {newer(c, a, k)}")

    incomparable = [
        (left, right)
        for left in range(1 << k)
        for right in range(left + 1, 1 << k)
        if not newer(left, right, k) and not newer(right, left, k)
    ]
    print(f"I.2 unordered pairs neither newer than the other: {len(incomparable)}")
    print("They are exactly the opposite pairs (a, a+128 mod 256).")


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part I

1) I.1 integer wrap-around and length checks
2) I.2 serial-number arithmetic
0) Quit
"""


def main() -> None:
    """Run the selected Part I menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches the selected I.1 or I.2 example.
    Raises: ``EOFError`` if standard input closes before Quit is selected.
    Cost: I.2 costs O(2^(3k) + 2^(2k)) = O(2^24 + 2^16) for k=8;
        I.1 costs O(65·256).
    """
    actions = {"1": _run_i1, "2": _run_i2}
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose 1, 2, or 0.")
            continue
        action()


if __name__ == "__main__":
    main()
