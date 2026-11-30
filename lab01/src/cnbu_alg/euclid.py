"""Euclidean algorithms, Bézout coefficients, and modular inverses."""

from dataclasses import dataclass

from .errors import NotInvertibleError


def gcd(a: int, b: int) -> int:
    """Return the nonnegative greatest common divisor of ``a`` and ``b``.

    Pre: ``a`` and ``b`` are integers.
    Post: Returns ``gcd(a,b) >= 0``; in particular, ``gcd(0,0) == 0``.
    Raises: None.
    Cost: O(log(max(|a|,|b|)+1)) Euclidean divisions.
    """
    # gcd(a, b) = gcd(|a|, |b|), so sign does not affect the result.
    a, b = abs(a), abs(b)
    while b:
        # Euclid's identity: gcd(a, b) = gcd(b, a mod b).
        a, b = b, a % b
    return a


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Return Bézout coefficients ``(g,x,y)`` for integers ``a`` and ``b``.

    Pre: ``a`` and ``b`` are integers.
    Post: ``g == gcd(a,b) >= 0`` and ``a*x + b*y == g``.
    Raises: None.
    Cost: O(log(max(|a|,|b|)+1)) Euclidean divisions.
    """
    # Each row satisfies the Bézout invariant r_i = a*x_i + b*y_i.
    old_r, r = abs(a), abs(b)
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        # Division step: old_r = q*r + (old_r mod r).
        q = old_r // r
        # New remainder: r_next = old_r - q*r.
        old_r, r = r, old_r - q * r
        # Preserve old_r = a*old_s + b*old_t for the new remainder.
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if a < 0:
        old_s = -old_s
    if b < 0:
        old_t = -old_t
    # Final Bézout identity: gcd(a, b) = a*old_s + b*old_t.
    return old_r, old_s, old_t


@dataclass(frozen=True)
class Step:
    """One Euclidean remainder row with ``r = a*x + b*y``; ``q=0`` marks initial rows."""

    q: int
    r: int
    x: int
    y: int


def egcd_trace(a: int, b: int, check: bool = True) -> list[Step]:
    """Return the extended-Euclid remainder trace.

    Pre: ``a`` and ``b`` are integers; ``check`` selects invariant assertions.
    Post: Each row satisfies ``r = a*x + b*y``; the rows include the initial
        remainders and each Euclidean division result.
    Raises: ``AssertionError`` if a Bézout invariant fails while ``check`` is true.
    Cost: O(log(max(|a|,|b|)+1)) rows and divisions.
    """
    # s_a and s_b convert signed inputs to nonnegative starting remainders:
    # r0 = |a| = a*s_a + b*0 and r1 = |b| = a*0 + b*s_b.
    sa = -1 if a < 0 else 1
    sb = -1 if b < 0 else 1
    # The Euclidean remainder sequence starts with (r0, r1) = (|a|, |b|).
    r0, r1 = abs(a), abs(b)
    # Their Bézout coefficient pairs are (x0, y0) = (s_a, 0) and
    # (x1, y1) = (0, s_b), so r_i = a*x_i + b*y_i.
    x0, y0 = sa, 0
    x1, y1 = 0, sb
    # Store rows of the form (q_i, r_i, x_i, y_i).
    rows: list[Step] = []

    def append(q: int, r: int, x: int, y: int) -> None:
        # Every recorded row represents the Bézout equation r = a*x + b*y.
        if check:
            assert r == a * x + b * y
        rows.append(Step(q, r, x, y))

    # Record r0 = a*s_a + b*0 as the first remainder row.
    append(0, r0, x0, y0)
    # When a = b = 0, gcd(a,b) = 0 and the zero row already satisfies 0 = a*0+b*0.
    if r0 == 0 and r1 == 0:
        return [Step(0, 0, 0, 0)]
    # Record r1 = a*0 + b*s_b as the second remainder row.
    append(0, r1, x1, y1)
    # Continue while the current divisor r1 is positive.
    while r1:
        # Euclidean division: r0 = q*r1 + rem, with 0 <= rem < r1.
        q, rem = divmod(r0, r1)
        # Since r0 = a*x0+b*y0 and r1 = a*x1+b*y1,
        # rem = r0-q*r1 = a*(x0-q*x1)+b*(y0-q*y1).
        x2, y2 = x0 - q * x1, y0 - q * y1
        # Store the new equation rem = a*x2 + b*y2 with its quotient q.
        append(q, rem, x2, y2)
        # Shift the pair (r0,r1) <- (r1,rem) for the next Euclidean division.
        r0, r1 = r1, rem
        # Shift the matching coefficient pairs in the same way.
        x0, x1 = x1, x2
        y0, y1 = y1, y2
    # The last positive remainder is gcd(a,b); rows contain the complete trace.
    return rows


def inverse(a: int, n: int) -> int:
    """Return the canonical multiplicative inverse of ``a`` modulo ``n``.

    Pre: ``a`` is an integer and ``n >= 2``.
    Post: Returns ``x`` in ``[0,n)`` such that ``a*x ≡ 1 (mod n)``.
    Raises: ``ValueError`` if ``n < 2``; ``NotInvertibleError`` if
        ``gcd(a,n) != 1``.
    Cost: O(log n) Euclidean divisions.
    """
    if n < 2:
        raise ValueError("modulus n must be at least 2")
    # egcd gives a*x + n*y = g; an inverse exists when g = 1.
    g, x, _ = egcd(a, n)
    if g != 1:
        raise NotInvertibleError(f"gcd({a}, {n}) = {g}; inverse does not exist")
    # From a*x + n*y = 1, reduce modulo n to obtain a*x = 1 (mod n).
    return x % n


def steps(a: int, b: int) -> int:
    """Count the Euclidean divisions for ``a`` and ``b``.

    Pre: ``a`` and ``b`` are integers.
    Post: Returns the number of divisions; returns 0 when ``b == 0``.
    Raises: None.
    Cost: O(log(max(|a|,|b|)+1)) divisions.
    """
    # Work with nonnegative remainders; each step replaces (a, b) by (b, a mod b).
    a, b = abs(a), abs(b)
    count = 0
    while b:
        # The counter records one division a = q*b + (a mod b).
        a, b = b, a % b
        count += 1
    return count
