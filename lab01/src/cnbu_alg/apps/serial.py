"""Compare serial numbers with the modular half-range rule."""


def newer(a: int, b: int, k: int) -> bool:
    """Compare serial numbers using the modular half-range rule.

    Pre: ``k >= 1`` and ``a`` and ``b`` are in ``[0,2**k)``.
    Post: Returns whether ``0 < (a-b) mod 2**k < 2**(k-1)``.
    Raises: ``ValueError`` if ``k < 1`` or either number is out of range.
    Cost: O(k) bit operations on ``k``-bit integers.
    """
    # A zero or negative width cannot describe a serial-number counter.
    if k < 1:
        raise ValueError("k must be positive")

    # Modulus is 2^k.
    modulus = 1 << k

    # Validate representable values.
    if not 0 <= a < modulus or not 0 <= b < modulus:
        raise ValueError("serial numbers must fit in k bits")

    # Modular subtraction gives the forward distance.
    difference = (a - b) % modulus

    # Exclude equality and the half-range ambiguity.
    return 0 < difference < modulus // 2
