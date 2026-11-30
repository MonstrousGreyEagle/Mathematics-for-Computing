"""Enumerate φ(n), factorizations, fields, and unit-group cyclicity."""

# Import the helper first; it configures ``src`` for both launch modes.
# Direct execution lacks the package path, so fall back to the sibling import.
try:
    from experiments._common import DATA, write_csv
except ModuleNotFoundError as exc:
    if exc.name != "experiments":
        raise
    from _common import DATA, write_csv
from cnbu_alg.euclid import gcd
from cnbu_alg.zn import Zn


def factorization(n: int) -> str:
    """Return ``n``'s factorization as a deterministic ``p^e`` product.

    Pre: ``n >= 1``.
    Post: Returns prime powers whose product is ``n`` (empty for ``n == 1``).
    Raises: None for integer inputs in the precondition.
    Cost: O(sqrt(n)) trial divisions.
    """
    remaining, factors, prime = n, [], 2
    while prime * prime <= remaining:
        exponent = 0
        while remaining % prime == 0:
            remaining //= prime
            exponent += 1
        if exponent:
            factors.append(f"{prime}^{exponent}")
        prime = 3 if prime == 2 else prime + 2
    if remaining > 1:
        factors.append(f"{remaining}^1")
    return "*".join(factors)


def _order(a: int, n: int) -> int:
    """Return least positive ``k`` with ``a^k ≡ 1 (mod n)``."""
    value, order = a % n, 1
    while value != 1:
        value = (value * a) % n
        order += 1
    return order


def run() -> list[dict[str, object]]:
    """Build and write the totient, factorization, and unit-group table.

    Pre: The project arithmetic modules and writable data directory are available.
    Post: Returns rows for 2 <= n <= 30 and writes ``phi_table.csv``.
    Raises: ``OSError`` if ``data/phi_table.csv`` cannot be created or written.
    Cost: ``φ(n) = |Z_n^×|``; order checks cost O(φ(n)^2) per ``n`` and
        O(∑_{n=2}^{30} n·φ(n)) overall.
    """
    rows = []
    for n in range(2, 31):
        phi = Zn(n).phi()
        units = [a for a in range(1, n) if gcd(a, n) == 1]
        cyclic = any(_order(a, n) == phi for a in units)
        rows.append({
            "n": n,
            "phi_n": phi,
            "factorization": factorization(n),
            "is_field": len(units) == n - 1,
            "unit_group_cyclic": cyclic,
        })
    write_csv(DATA / "phi_table.csv", list(rows[0]), rows)
    return rows


if __name__ == "__main__":
    rows = run()
    print([row["n"] for row in rows if row["unit_group_cyclic"]])
