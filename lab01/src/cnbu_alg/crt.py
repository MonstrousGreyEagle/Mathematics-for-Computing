"""Chinese remainder reconstruction and finite-ring map checks."""

from .errors import InconsistentSystemError
from .euclid import gcd, inverse


def _validate_system(residues: list[int], moduli: list[int]) -> None:
    # Require one modulus per residue.
    if len(residues) != len(moduli):
        raise ValueError("residues and moduli must have the same length")
    # Moduli must be positive.
    if any(n < 1 for n in moduli):
        raise ValueError("all moduli must be positive")


def crt_coprime(residues: list[int], moduli: list[int]) -> int:
    """Reconstruct the canonical solution for pairwise-coprime moduli.

    Pre: ``residues`` and ``moduli`` have equal lengths; every modulus is
        positive and the moduli are pairwise coprime.
    Post: Returns ``x`` in ``[0, prod(moduli))`` satisfying each congruence.
    Raises: ``ValueError`` for unequal lengths, nonpositive moduli, or moduli
        that are not pairwise coprime.
    Cost: O(k² log M), where ``k`` is the number of congruences and ``M`` is
        the product of the moduli.
    """
    _validate_system(residues, moduli)
    # Check pairwise coprimality.
    for i, ni in enumerate(moduli):
        for nj in moduli[i + 1 :]:
            if gcd(ni, nj) != 1:
                raise ValueError("moduli must be pairwise coprime")
    # Product is the solution period.
    product = 1
    for n in moduli:
        product *= n
    # Accumulate CRT terms, then reduce modulo the product.
    result = 0
    for residue, n in zip(residues, moduli):
        # partial is the product of the other moduli.
        partial = product // n
        if n == 1:
            # Modulo 1 needs no inverse.
            inverse_partial = 0
        else:
            # The inverse forms the CRT idempotent.
            inverse_partial = inverse(partial, n)
        result += (residue % n) * partial * inverse_partial
    return result % product


def crt_general(residues: list[int], moduli: list[int]) -> tuple[int, int]:
    """Solve a possibly non-coprime system of congruences.

    Pre: ``residues`` and ``moduli`` have equal lengths and every modulus is
        positive.
    Post: Returns ``(x, period)`` with ``0 <= x < period`` and ``period`` the
        least common multiple of the moduli; ``x`` satisfies every congruence.
    Raises: ``ValueError`` for unequal lengths or nonpositive moduli;
        ``InconsistentSystemError`` when no common solution exists.
    Cost: O(k log M), where ``k`` is the number of congruences and ``M`` is
        the largest intermediate period.
    """
    _validate_system(residues, moduli)
    # Merge congruences incrementally; start with x=0, period=1.
    x, period = 0, 1
    for residue, modulus in zip(residues, moduli):
        # Compatibility requires difference divisible by gcd(period, modulus).
        target = residue % modulus
        common = gcd(period, modulus)
        difference = target - x
        if difference % common:
            # No common solution exists.
            raise InconsistentSystemError(
                f"inconsistent congruences modulo {period} and {modulus}"
            )
        # Reduce by the shared factor; the reduced modulus is coprime.
        reduced = modulus // common
        if reduced == 1:
            # No adjustment when the modulus adds no period.
            multiplier = 0
        else:
            # Solve for the multiplier modulo the reduced modulus.
            multiplier = (
                (difference // common) * inverse(period // common, reduced)
            ) % reduced
        # New period is lcm(old period, modulus).
        new_period = period * reduced
        # Keep the least nonnegative representative.
        x = (x + period * multiplier) % new_period
        period = new_period
    return x, period


def crt_map(x: int, moduli: list[int]) -> tuple[int, ...]:
    """Map an integer to its tuple of residue coordinates.

    Pre: ``x`` is an integer and every modulus is positive.
    Post: Returns ``(x % n for n in moduli)`` as a tuple.
    Raises: ``ValueError`` if any modulus is nonpositive.
    Cost: O(k) residue reductions for ``k`` moduli.
    """
    # Require positive moduli; an empty list maps to ().
    if any(n < 1 for n in moduli):
        raise ValueError("all moduli must be positive")
    # Compute the coordinate vector.
    return tuple(x % n for n in moduli)


def is_ring_iso(N: int, moduli: list[int]) -> bool:
    """Exhaustively test whether the CRT coordinate map is a ring isomorphism.

    Pre: ``N >= 1`` and every component modulus is positive.
    Post: Returns true exactly when the map is bijective and preserves
        addition and multiplication on the finite rings.
    Raises: ``ValueError`` if ``N`` or a component modulus is nonpositive.
    Cost: O(N² k), where ``k`` is the number of component moduli.
    """
    if N < 1 or any(n < 1 for n in moduli):
        raise ValueError("N and component moduli must be positive")
    # Equal cardinalities are necessary for bijection.
    target_size = 1
    for n in moduli:
        target_size *= n
    if target_size != N:
        return False
    # Cache coordinate images.
    images = [crt_map(x, moduli) for x in range(N)]
    if len(set(images)) != N:
        return False
    # Check addition and multiplication coordinate-wise.
    for x in range(N):
        for y in range(N):
            image_sum = tuple((a + b) % n for a, b, n in zip(images[x], images[y], moduli))
            image_product = tuple((a * b) % n for a, b, n in zip(images[x], images[y], moduli))
            if image_sum != images[(x + y) % N]:
                return False
            if image_product != images[(x * y) % N]:
                return False
    return True
