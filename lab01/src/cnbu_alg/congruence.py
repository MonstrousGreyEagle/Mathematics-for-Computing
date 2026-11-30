"""Solvers for one-variable linear congruences."""

from .euclid import gcd, inverse


def solve_linear(a: int, b: int, n: int) -> list[int]:
    """Return the solutions to ``a*x ≡ b (mod n)`` in canonical order.

    Pre: ``a`` and ``b`` are integers and ``n >= 1``.
    Post: Returns all solutions in sorted order in ``[0,n)``; returns ``[]``
        when the congruence is unsolvable.
    Raises: ``ValueError`` if ``n < 1``.
    Cost: O(log n + d log d), where ``d = gcd(a,n)``.
    """
    if n < 1:
        raise ValueError("n must be positive")
    # Require the canonical residue range [0,n).
    d = gcd(a, n)
    # d ∤ b implies no solutions.
    if b % d:
        return []
    # Reduce by d = gcd(a,n); then gcd(a/d,n/d)=1.
    reduced_modulus = n // d
    if reduced_modulus == 1:
        # Modulo one, choose the canonical representative 0.
        x0 = 0
    else:
        # x₀ ≡ inverse(a/d,n/d)·(b/d) (mod n/d).
        x0 = (inverse(a // d, reduced_modulus) * (b // d)) % reduced_modulus
    # x ≡ x₀ + k(n/d) (mod n), k = 0,…,d−1.
    return sorted((x0 + k * reduced_modulus) % n for k in range(d))


def solve_linear_bf(a: int, b: int, n: int) -> list[int]:
    """Enumerate solutions to ``a*x ≡ b (mod n)`` as a reference solver.

    Pre: ``a`` and ``b`` are integers and ``n >= 1``.
    Post: Returns exactly the canonical solutions ``x`` in ``[0,n)``.
    Raises: ``ValueError`` if ``n < 1``.
    Cost: O(n) candidate checks.
    """
    if n < 1:
        raise ValueError("n must be positive")
    # Enumerate canonical residues modulo n.
    return [x for x in range(n) if (a * x - b) % n == 0]
