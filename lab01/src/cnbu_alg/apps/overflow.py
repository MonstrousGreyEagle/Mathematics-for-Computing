"""Unsigned wrap-around and overflow-safe length checks."""


def wrap_add(x: int, y: int, w: int) -> int:
    """Return the unsigned ``w``-bit wrapped sum of ``x`` and ``y``.

    Pre: ``x`` and ``y`` are integers and ``w >= 1``.
    Post: Returns ``(x+y) mod 2**w`` in ``[0,2**w)``.
    Raises: ``ValueError`` if ``w < 1``.
    Cost: O(w) bit operations on ``w``-bit values.
    """
    if w < 1:
        raise ValueError("width w must be positive")
    return (x + y) % (1 << w)


def checked_add(x: int, y: int, w: int) -> int:
    """Add two unsigned ``w``-bit values and reject overflow.

    Pre: ``x`` and ``y`` are integers and ``w >= 1``.
    Post: Returns ``x+y`` when the sum is less than ``2**w``.
    Raises: ``ValueError`` if ``w < 1`` or either operand is out of range;
        ``OverflowError`` if the sum does not fit in ``w`` bits.
    Cost: O(w) bit operations on ``w``-bit values.
    """
    if w < 1:
        raise ValueError("width w must be positive")
    limit = 1 << w
    if not 0 <= x < limit or not 0 <= y < limit:
        raise ValueError("operands must fit in the unsigned width")
    total = x + y
    if total >= limit:
        raise OverflowError(f"{x} + {y} exceeds the unsigned {w}-bit range")
    return total


def vulnerable_check(h: int, p: int) -> bool:
    """Apply the vulnerable 8-bit wrapped length check.

    Pre: ``h`` and ``p`` are byte values in ``0..255``.
    Post: Returns whether ``(h+p) mod 256 <= 64``.
    Raises: ``ValueError`` if either input is outside the byte range.
    Cost: O(1) byte operations.
    """
    if not 0 <= h <= 255 or not 0 <= p <= 255:
        raise ValueError("h and p must be bytes")
    return wrap_add(h, p, 8) <= 64


def safe_check(h: int, p: int) -> bool:
    """Check the unreduced 8-bit length and payload sum.

    Pre: ``h`` and ``p`` are byte values in ``0..255``.
    Post: Returns whether the mathematical sum ``h+p <= 64``.
    Raises: ``ValueError`` if either input is outside the byte range.
    Cost: O(1) byte operations.
    """
    if not 0 <= h <= 255 or not 0 <= p <= 255:
        raise ValueError("h and p must be bytes")
    return h + p <= 64
