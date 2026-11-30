"""Interactive menu for the Part G polynomial and AES-field exercises."""

from __future__ import annotations

import sys
from pathlib import Path


# Support both ``python experiments/lab_g.py`` and ``python -m experiments.lab_g``.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for path in (ROOT, SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from cnbu_alg.poly import PolyFp, QuotientRing, gf256_mul, is_irreducible_small, xtime


def extension_rows() -> list[dict[str, object]]:
    """Calculate the G.2/G.3 rows for the shared extension-check CSV.

    Pre: The polynomial quotient-ring and AES byte APIs are importable.
    Post: Returns the irreducibility, quotient inverse, and AES checkpoint rows.
    Raises: ``ValueError`` from the polynomial/AES APIs; ``NotInvertibleError``
        from ``QuotientRing.inverse``; no file errors (this function writes no files).
    Cost: Fixed enumeration through degree five plus constant-size byte checks.
    """
    rows: list[dict[str, object]] = []
    for degree, expected in enumerate((2, 1, 2, 3, 6), 1):
        count = 0
        for mask in range(1 << degree):
            coefficients = [(mask >> i) & 1 for i in range(degree)] + [1]
            count += is_irreducible_small(PolyFp(coefficients, 2))
        rows.append({
            "check": f"monic_irreducibles_F2_degree_{degree}",
            "value": count,
            "expected": expected,
            "matches": count == expected,
        })

    quotient = QuotientRing(PolyFp([1, 1, 0, 1], 2))
    inverse_x = quotient.inverse(PolyFp([0, 1], 2))
    rows.append({
        "check": "inverse_x_mod_x3+x+1",
        "value": inverse_x.coeffs,
        "expected": (1, 0, 1),
        "matches": inverse_x == PolyFp([1, 0, 1], 2),
    })
    for left, right, expected in ((0x57, 0x83, 0xC1), (0x57, 0x13, 0xFE)):
        value = gf256_mul(left, right)
        rows.append({
            "check": f"gf256_{left:02x}_{right:02x}",
            "value": value,
            "expected": expected,
            "matches": value == expected,
        })
    return rows


def run_g2_checkpoint() -> bool:
    """Print and verify the G.2 quotient-ring and irreducibility checkpoint.

    Pre: The ``cnbu_alg.poly`` implementation is importable.
    Post: Prints the inverse and five counts; returns whether they match the PDF.
    Raises: ``ValueError`` from polynomial construction or arithmetic;
        ``NotInvertibleError`` if the quotient element is not invertible.
    Cost: Fixed enumeration of monic polynomials through degree five.
    """
    modulus = PolyFp([1, 1, 0, 1], 2)  # X^3 + X + 1
    inverse = QuotientRing(modulus).inverse(PolyFp([0, 1], 2))
    counts: list[int] = []
    for degree in range(1, 6):
        count = 0
        for mask in range(1 << degree):
            coefficients = [(mask >> i) & 1 for i in range(degree)] + [1]
            count += is_irreducible_small(PolyFp(coefficients, 2))
        counts.append(count)

    passed = inverse.coeffs == (1, 0, 1) and counts == [2, 1, 2, 3, 6]
    print("G.2 checkpoint")
    print(
        "inverse of X modulo X^3+X+1 over F2: "
        f"X^2+1 (coeffs {list(inverse.coeffs)})"
    )
    print(f"counts of monic irreducible F2 polynomials degrees 1..5: {counts}")
    print("PASS" if passed else "FAIL")
    return passed


def run_g3_experiment() -> bool:
    """Print and verify both AES finite-field product checkpoints.

    Pre: AES byte operations from ``cnbu_alg.poly`` are importable.
    Post: Prints the two products; returns whether both match the PDF.
    Raises: ``ValueError`` from the AES byte API for invalid byte arguments.
    Cost: O(8) byte-field steps.
    """
    product_1 = gf256_mul(0x57, 0x83)
    product_2 = gf256_mul(0x57, 0x13)

    print("G.3 checkpoint")
    print(f"0x57 * 0x83 = 0x{product_1:02X} (expected 0xC1)")
    print(f"0x57 * 0x13 = 0x{product_2:02X} (expected 0xFE)")
    passed = (product_1, product_2) == (0xC1, 0xFE)
    print("PASS" if passed else "FAIL")
    return passed


def _read_byte(prompt: str) -> int:
    """Read one byte as decimal or with a ``0x`` hexadecimal prefix."""
    raw = input(prompt).strip()
    try:
        value = int(raw, 0)
    except ValueError:
        # Base zero rejects decimal strings with leading zeroes; accept those
        # as ordinary decimal input as well.
        value = int(raw, 10)
    if not 0 <= value <= 0xFF:
        raise ValueError("enter a byte from 0 to 255 (0x00 to 0xFF)")
    return value


def run_custom_xtime() -> None:
    """Read a byte and print its AES ``xtime`` result.

    Pre: Standard input and output are available.
    Post: Prints the result, or reports invalid byte input (``ValueError``).
    Raises: ``EOFError`` if input closes before a byte is read.
    Cost: O(1) byte operations.
    """
    try:
        value = _read_byte("Enter byte a (decimal or 0x hex): ")
    except ValueError as error:
        print(f"Invalid byte: {error}")
        return
    result = xtime(value)
    print(f"xtime(0x{value:02X}) = 0x{result:02X} ({result})")


def run_custom_gf256_mul() -> None:
    """Read two bytes and print their AES ``GF(256)`` product.

    Pre: Standard input and output are available.
    Post: Prints the product, or reports invalid byte input (``ValueError``).
    Raises: ``EOFError`` if input closes before both bytes are read.
    Cost: O(8) shift-and-add byte steps.
    """
    try:
        left = _read_byte("Enter byte a (decimal or 0x hex): ")
        right = _read_byte("Enter byte b (decimal or 0x hex): ")
    except ValueError as error:
        print(f"Invalid byte: {error}")
        return
    result = gf256_mul(left, right)
    print(
        f"gf256_mul(0x{left:02X}, 0x{right:02X}) = "
        f"0x{result:02X} ({result})"
    )


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part G
Polynomial quotient rings and the AES field GF(2^8)

1) G.2 quotient-ring and irreducibility checkpoints
2) G.3 AES GF(256) experiment and checkpoints
3) Custom xtime(a) calculation
4) Custom gf256_mul(a, b) calculation
0) Quit
"""


def main() -> None:
    """Run the Part G menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches G.2, G.3, and custom AES byte calculations.
    Raises: ``EOFError`` if standard input closes before Quit; propagates
        ``ValueError`` or ``NotInvertibleError`` from selected operations.
    Cost: Depends on the selected menu actions.
    """
    actions = {
        "1": run_g2_checkpoint,
        "2": run_g3_experiment,
        "3": run_custom_xtime,
        "4": run_custom_gf256_mul,
    }
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 0 to 4.")
            continue
        action()


if __name__ == "__main__":
    main()
