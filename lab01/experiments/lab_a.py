"""Run the Part A.3/A.4 residue, well-definedness, and partition checks."""

from __future__ import annotations

import csv
import random
import sys
from pathlib import Path
from typing import Callable


# The source tree is one directory above this experiments directory.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cnbu_alg.euclid import gcd, inverse
from cnbu_alg.modexp import modpow_rl
from cnbu_alg.zn import Residue, Zn


def check_well_defined(
    f: Callable[[int], int],
    n: int,
    m: int,
    trials: int = 1000,
) -> tuple[int, int] | None:
    """Sample representatives and return a well-definedness counterexample.

    Pre: ``n,m > 0`` and ``trials >= 0``; ``f`` accepts integers.
    Post: Returns ``None`` or a pair ``(a,a+kn)`` with distinct images mod m.
    Raises: ``ValueError`` if either modulus is nonpositive or trials is negative.
    Cost: O(trials * cost(f)) function evaluations.
    """
    if n <= 0 or m <= 0 or trials < 0:
        raise ValueError("moduli must be positive and trials nonnegative")

    # Fixed seed keeps samples reproducible; use nonnegative representatives.
    rng = random.Random(3)
    for _ in range(trials):
        representative = rng.randint(0, 10_000)
        multiple = rng.randint(0, 1_000)
        # Equivalent representatives: a' = a + k n.
        other = representative + multiple * n
        # Well-definedness requires f(a') = f(a) (mod m).
        if f(representative) % m != f(other) % m:
            return representative, other
    return None



def power_two_residue(exponent: int, modulus: int) -> int:
    """Return ``2**exponent mod modulus`` including invertible negative powers.

    Pre: ``modulus > 0``; for negative exponents, 2 is invertible modulo it.
    Post: Returns the canonical residue in ``[0, modulus)``.
    Raises: ``ValueError`` for a nonpositive modulus or a noninvertible negative power.
    Cost: O(log |exponent|) modular multiplications.
    """
    if modulus <= 0:
        raise ValueError("modulus must be positive")
    if modulus == 1:
        return 0
    if exponent >= 0:
        # Use modular exponentiation for nonnegative powers.
        return modpow_rl(2, exponent, modulus)
    if gcd(2, modulus) != 1:
        raise ValueError("negative powers require 2 to be invertible modulo the target")
    # 2^(-k) uses the modular inverse of 2.
    return modpow_rl(inverse(2, modulus), -exponent, modulus)


def power_two_map_is_well_defined(n: int, m: int) -> bool:
    """Check whether ``a ↦ 2**a`` is well-defined from ``Z_n`` to ``Z_m``.

    Pre: ``n,m > 0``.
    Post: Returns whether ``2**n ≡ 1 (mod m)``.
    Raises: ``ValueError`` if either modulus is nonpositive.
    Cost: O(log n) modular multiplications.
    """
    if n <= 0 or m <= 0:
        raise ValueError("moduli must be positive")
    # Replacing a by a+kn multiplies 2^a by (2^n)^k.
    return power_two_residue(n, m) == 1 % m


def verify_unit_zero_divisor_partition(first_n: int = 2, last_n: int = 60) -> bool:
    """Check the unit/zero-divisor partition for every modulus in a range.

    Pre: ``2 <= first_n <= last_n``.
    Post: Returns whether each nonzero residue belongs to exactly one class.
    Raises: ``ValueError`` for an invalid range.
    Cost: O(sum(n) for n in the requested range) residue classifications.
    """
    if first_n < 2 or last_n < first_n:
        raise ValueError("require 2 <= first_n <= last_n")

    for modulus in range(first_n, last_n + 1):
        ring = Zn(modulus)
        # Classify residues and store canonical representatives.
        units = {residue.value for residue in ring.units()}
        zero_divisors = {residue.value for residue in ring.zero_divisors()}
        # Check the partition of nonzero residues.
        nonzero = set(range(1, modulus))

        print("modulus: ",modulus,",units: ",len(units),", zero_divisors: ",len(zero_divisors),", nonzero: ",len(nonzero))

        # Check union and disjointness explicitly.
        if units | zero_divisors != nonzero or units & zero_divisors:
            return False
        # each nonzero should either be a unit or a zero_dvisor 
        if len(units) + len(zero_divisors) != len(nonzero):
            return False
    return True


def cancellation_witnesses(modulus: int) -> dict[int, tuple[int, int]]:
    """Find cancellation-failure witnesses in ``Z_modulus``.

    Pre: ``modulus >= 2``.
    Post: Maps each failing multiplier to a pair ``b != c`` with equal products.
    Raises: ``ValueError`` if ``modulus < 2``.
    Cost: O(modulus**2) modular products.
    """
    if modulus < 2:
        raise ValueError("modulus must be at least 2")

    witnesses: dict[int, tuple[int, int]] = {}
    for a in range(modulus):
        # Repeated outputs for distinct inputs witness failed cancellation.
        first_for_product: dict[int, int] = {}
        for b in range(modulus):
            # Cancellation failure is a*b = a*c (mod n) with b != c.
            product = (a * b) % modulus
            if product in first_for_product:
                witnesses[a] = (first_for_product[product], b)
                break
            first_for_product[product] = b
    return witnesses


def run() -> list[dict[str, object]]:
    """Run the required A.3/A.4 checks and save their evidence table.

    Pre: The ``cnbu_alg`` source tree and writable ``data`` directory are
        available.
    Post: Returns four representative-check rows, one partition row, and
        cancellation witnesses; writes ``data/well_definedness.csv``.
    Raises: Propagates arithmetic, assertion, and filesystem errors.
    Cost: O(4T + N² log N + m²), where ``T`` is the A.3 trial count,
        ``N`` is the largest partition modulus, and ``m`` is the cancellation
        modulus 20.
    """
    cases = (
        ("identity", lambda value: value, 8, 5, 8 % 5 == 0),
        ("identity", lambda value: value, 8, 4, 8 % 4 == 0),
        ("2^a", lambda value: power_two_residue(value, 5), 4, 5,
         power_two_map_is_well_defined(4, 5)),
        ("2^a", lambda value: power_two_residue(value, 5), 3, 5,
         power_two_map_is_well_defined(3, 5)),
    )
    rows: list[dict[str, object]] = []
    for name, function, source_modulus, target_modulus, exact in cases:
        witness = check_well_defined(function, source_modulus, target_modulus)
        rows.append({
            "function": name,
            "source_modulus": source_modulus,
            "target_modulus": target_modulus,
            "counterexample": witness if witness is not None else "none",
            "well_defined": exact,
        })

    partition_ok = all(
        (({residue.value for residue in Zn(n).units()}
          | {residue.value for residue in Zn(n).zero_divisors()}) == set(range(1, n))
         and not ({residue.value for residue in Zn(n).units()}
                  & {residue.value for residue in Zn(n).zero_divisors()}))
        for n in range(2, 61)
    )
    rows.append({
        "function": "partition_check",
        "source_modulus": "2..60",
        "target_modulus": "",
        "counterexample": "ok" if partition_ok else "failure",
        "well_defined": partition_ok,
    })
    for multiplier, witness in cancellation_witnesses(20).items():
        rows.append({
            "function": "cancellation_failure",
            "source_modulus": 20,
            "target_modulus": "",
            "counterexample": f"a={multiplier},b={witness[0]},c={witness[1]}",
            "well_defined": "",
        })

    output = ROOT / "data" / "well_definedness.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Task A.3/A.4 checks complete: wrote {len(rows)} rows to {output}")
    return rows


def _read_int(prompt: str, minimum: int | None = None, default: int | None = None) -> int:
    """Read an integer and retry until it satisfies an optional minimum."""
    while True:
        raw = input(prompt)
        if not raw.strip() and default is not None:
            return default
        try:
            value = int(raw)
        except ValueError:
            print("Please enter an integer.")
            continue
        if minimum is not None and value < minimum:
            print(f"Enter a value at least {minimum}.")
            continue
        return value


def _menu_a3_checks() -> None:
    """Run exactly the four representative checks required by A.3."""
    # A.3 asks whether the identity and power-of-two maps are well-defined.
    cases = (
        ("identity", lambda a: a, "identity", 8, 5),
        ("identity", lambda a: a, "identity", 8, 4),
        ("2^a", lambda a: power_two_residue(a, 5), "power", 4, 5),
        ("2^a", lambda a: power_two_residue(a, 5), "power", 3, 5),
    )
    print("Task A.3: check_well_defined (fixed random seed 3)")
    for name, function, criterion, n, m in cases:
        # check_well_defined compares f(a) and f(a+k*n) modulo m.
        witness = check_well_defined(function, n, m)
        exact = n % m == 0 if criterion == "identity" else power_two_map_is_well_defined(n, m)
        print(
            f"f(a)={name}: compare f(a) with f(a+k*n) "
            f"(n={n}, mod m={m}); "
            f"sample={witness if witness is not None else 'no counterexample'}; "
            f"exact={'well-defined' if exact else 'not well-defined'}"
        )


def _menu_custom_representative() -> None:
    """Run the A.3 representative test for a selected map and parameters."""
    print("Choose f(a): 1) a   2) 2**a")
    while True:
        map_kind = _read_int("map [1]: ", 1, default=1)
        if map_kind in (1, 2):
            break
        print("Choose map 1 or 2.")

    n = _read_int("shift modulus n: ", 1)
    m = _read_int("output modulus m: ", 1)
    trials = _read_int("random trials [1000]: ", 0, default=1000)

    if map_kind == 1:
        function = lambda value: value
        map_name = "f(a)=a"
        exact = n % m == 0
    else:
        function = lambda value: power_two_residue(value, m)
        map_name = "f(a)=2**a"
        exact = power_two_map_is_well_defined(n, m)

    # The paper's experiment draws a and k inside check_well_defined.
    witness = check_well_defined(function, n, m, trials)
    if witness is None:
        print(f"Map {map_name}; no random counterexample found in {trials} trials.")
    else:
        representative, other = witness
        first_image = function(representative) % m
        second_image = function(other) % m
        print(
            f"Map {map_name}; random A.3 witness f(a) mod m vs f(a+k*n) mod m: "
            f"a={representative}, a+k*n={other}; "
            f"images={first_image}, {second_image} (mod {m})"
        )
    print(f"Exact result: {'well-defined' if exact else 'not well-defined'}")


def _menu_partition() -> None:
    """Check the unit/zero-divisor partition over a user-selected range."""
    first_n = _read_int("First modulus [2]: ", 2, default=2)
    last_n = _read_int("Last modulus [60]: ", first_n, default=60)
    # Z_n \ {0} = units disjoint union nonzero zero divisors.
    result = verify_unit_zero_divisor_partition(first_n, last_n)
    print(f"Partition {first_n} <= n <= {last_n}: {'PASS' if result else 'FAIL'}")


def _menu_cancellation() -> None:
    """Print cancellation-failure witnesses for a selected `modulus`."""
    modulus = _read_int("Modulus [20]: ", 2, default=20)
    witnesses = cancellation_witnesses(modulus)
    print(f"Cancellation failures in Z_{modulus}: {sorted(witnesses)}")
    for a, (b, c) in sorted(witnesses.items()):
        # a*b = a*c (mod n) while b != c is the failure being exhibited.
        print(f"a={a}, b={b}, c={c}: {(a*b) % modulus} (mod {modulus})")


def _show_cayley_table(table: list[list[int]], symbol: str) -> None:
    """Print ``table[i][j]`` with aligned row/column labels."""
    size = len(table)
    width = max(3, len(str(size - 1)))
    print(" " * (width + 2) + " ".join(f"{j:>{width}}" for j in range(size)))
    for row_index, row in enumerate(table):
        print(f"{row_index:>{width}} {symbol} " + " ".join(f"{value:>{width}}" for value in row))


def _menu_residue_arithmetic() -> None:
    """Show A.2 addition, subtraction, negation, multiplication, and powers."""
    modulus = _read_int("Modulus n (>= 2): ", 2)
    a = _read_int("a: ")
    b = _read_int("b: ")
    exponent = _read_int("nonnegative exponent k: ", 0)
    x, y = Residue(a, modulus), Residue(b, modulus)
    print(f"x = {x}; y = {y}")
    # [a]_n + [b]_n = [a+b]_n.
    print(f"x + y = {x + y}")
    # [a]_n - [b]_n = [a-b]_n.
    print(f"x - y = {x - y}")
    # -[a]_n = [-a]_n.
    print(f"-x = {-x}")
    # [a]_n * [b]_n = [a*b]_n.
    print(f"x * y = {x * y}")
    # [a]_n^k = [a^k]_n.
    print(f"x ** {exponent} = {x ** exponent}")


def _menu_checkpoint() -> None:
    """Display the handout's required Z_20 and A.3 checkpoint values."""
    # A.2/A.4 checkpoint: units and nonzero zero divisors in Z_20.
    modulus = _read_int("Modulus n (>= 2): ", 2)
    ring = Zn(modulus)
    print(f"Z_{modulus} units: {[x.value for x in ring.units()]}")
    # Euler's totient counts the invertible residue classes modulo n, so this
    # value should equal the number of entries in the units list above.
    print(f"phi({modulus}) = {ring.phi()}")
    print(f"Z_{modulus} nonzero zero divisors: {[x.value for x in ring.zero_divisors()]}")
    if modulus == 20:
        # A.3 checkpoint: the four required well-definedness decisions.
        _menu_a3_checks()


def _menu_cayley_tables() -> None:
    """Print addition and multiplication Cayley tables for Z_n."""
    modulus = _read_int("Modulus n (>= 2): ", 2)
    ring = Zn(modulus)
    print(f"Addition table for Z_{modulus}:")
    # Addition-table entry T[a][b] = (a+b) mod n.
    _show_cayley_table(ring.cayley_table("+"), "+")
    print(f"Multiplication table for Z_{modulus}:")
    # Multiplication-table entry T[a][b] = (a*b) mod n.
    _show_cayley_table(ring.cayley_table("*"), "*")


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part A
Residues, well-definedness, units, zero divisors, and cancellation

1) A.3 check_well_defined required cases
2) A.3 custom representative test f(a) mod m vs f(a+k*n) mod m
3) A.4 unit/zero-divisor partition
4) A.4 cancellation failures
5) residue arithmetic
6) Checkpoint
7) Cayley tables
0) Quit
"""


def main() -> None:
    """Run the Part A menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches selected Part A checks until Quit is selected.
    Raises: ``EOFError`` if standard input closes before Quit.
    Cost: Depends on the selected menu actions.
    """
    actions = {
        "1": _menu_a3_checks,
        "2": _menu_custom_representative,
        "3": _menu_partition,
        "4": _menu_cancellation,
        "5": _menu_residue_arithmetic,
        "6": _menu_checkpoint,
        "7": _menu_cayley_tables,
    }
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 0 to 8.")
            continue
        try:
            action()
        except (ValueError, TypeError) as exc:
            print(f"Input error: {exc}")


if __name__ == "__main__":
    main()

