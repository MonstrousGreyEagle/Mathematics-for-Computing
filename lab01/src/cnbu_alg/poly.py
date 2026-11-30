"""Polynomials over prime fields and small quotient rings (low degree first)."""

from dataclasses import dataclass
from itertools import product

from ._util import is_prime
from .errors import NotInvertibleError
from .euclid import inverse


@dataclass(frozen=True, eq=False)
class PolyFp:
    """Polynomial over :math:`F_p`, stored low-degree first and normalized."""

    coeffs: tuple[int, ...]
    p: int

    def __init__(self, coefficients, p: int) -> None:
        """Create a normalized polynomial over prime field ``F_p``.

        Pre: ``coefficients`` is iterable and ``p`` is an integer prime.
        Post: Stores coefficients modulo ``p`` in low-to-high order, with
            trailing zeroes removed.
        Raises: ``ValueError`` if ``p`` is not prime; ``TypeError`` or
            ``ValueError`` if a coefficient cannot be converted to an integer.
        Cost: O(d) coefficient conversions for ``d`` supplied coefficients.
        """
        if not is_prime(p):
            raise ValueError("p must be prime")
        values = [int(value) % p for value in coefficients]
        while values and values[-1] == 0:
            values.pop()
        object.__setattr__(self, "coeffs", tuple(values))
        object.__setattr__(self, "p", p)

    @property
    def degree(self) -> int:
        """Return the normalized polynomial degree.

        Pre: This is a normalized ``PolyFp`` instance.
        Post: Returns the largest nonzero coefficient index, or ``-1`` for zero.
        Raises: None.
        Cost: O(1).
        """
        return len(self.coeffs) - 1

    def _check(self, other: "PolyFp") -> None:
        if not isinstance(other, PolyFp) or self.p != other.p:
            raise ValueError("polynomials must use the same prime field")

    def __eq__(self, other: object) -> bool:
        """Compare normalized coefficients and prime fields.

        Pre: ``other`` may be any object.
        Post: Returns whether ``other`` is a ``PolyFp`` with the same ``p`` and
            coefficients; returns ``NotImplemented`` for another type.
        Raises: None.
        Cost: O(d) comparisons for polynomials of degree at most ``d``.
        """
        return isinstance(other, PolyFp) and self.p == other.p and self.coeffs == other.coeffs

    def __add__(self, other: "PolyFp") -> "PolyFp":
        """Add two polynomials coefficientwise modulo ``p``.

        Pre: ``other`` is a ``PolyFp`` over the same prime field.
        Post: Returns the normalized polynomial sum.
        Raises: ``ValueError`` if the operand is not a ``PolyFp`` over the
            same prime field.
        Cost: O(max(deg(self), deg(other)) + 1) coefficient operations.
        """
        self._check(other)
        size = max(len(self.coeffs), len(other.coeffs))
        return PolyFp(
            [(self.coeffs[i] if i < len(self.coeffs) else 0)
             + (other.coeffs[i] if i < len(other.coeffs) else 0) for i in range(size)],
            self.p,
        )

    def __sub__(self, other: "PolyFp") -> "PolyFp":
        """Subtract two polynomials coefficientwise modulo ``p``.

        Pre: ``other`` is a ``PolyFp`` over the same prime field.
        Post: Returns the normalized polynomial difference.
        Raises: ``ValueError`` if the operand is not a ``PolyFp`` over the
            same prime field.
        Cost: O(max(deg(self), deg(other)) + 1) coefficient operations.
        """
        self._check(other)
        size = max(len(self.coeffs), len(other.coeffs))
        return PolyFp(
            [(self.coeffs[i] if i < len(self.coeffs) else 0)
             - (other.coeffs[i] if i < len(other.coeffs) else 0) for i in range(size)],
            self.p,
        )

    def __mul__(self, other: "PolyFp") -> "PolyFp":
        """Multiply two polynomials by coefficient convolution modulo ``p``.

        Pre: ``other`` is a ``PolyFp`` over the same prime field.
        Post: Returns the normalized polynomial product.
        Raises: ``ValueError`` if the operand is not a ``PolyFp`` over the
            same prime field.
        Cost: O(deg(self) * deg(other)) coefficient products when both are
            nonzero.
        """
        self._check(other)
        if not self.coeffs or not other.coeffs:
            return PolyFp([], self.p)
        result = [0] * (len(self.coeffs) + len(other.coeffs) - 1)
        for i, a in enumerate(self.coeffs):
            for j, b in enumerate(other.coeffs):
                result[i + j] = (result[i + j] + a * b) % self.p
        return PolyFp(result, self.p)

    def divmod(self, other: "PolyFp") -> tuple["PolyFp", "PolyFp"]:
        """Divide by a nonzero polynomial over the same prime field.

        Pre: ``other`` is nonzero and uses the same prime field as ``self``.
        Post: Returns ``(q,r)`` with ``self=q*other+r`` and either ``r == 0``
            or ``degree(r) < degree(other)``.
        Raises: ``ValueError`` for a zero divisor polynomial or mismatched
            fields/types.
        Cost: O(deg(self) * deg(other)) field operations with dense coefficients.
        """
        self._check(other)
        if not other.coeffs:
            raise ValueError("division by the zero polynomial")
        remainder = list(self.coeffs)
        quotient = [0] * max(0, len(self.coeffs) - len(other.coeffs) + 1)
        lead_inverse = inverse(other.coeffs[-1], self.p)
        while remainder and len(remainder) >= len(other.coeffs):
            shift = len(remainder) - len(other.coeffs)
            factor = (remainder[-1] * lead_inverse) % self.p
            quotient[shift] = factor
            for i, coefficient in enumerate(other.coeffs):
                remainder[shift + i] = (remainder[shift + i] - factor * coefficient) % self.p
            while remainder and remainder[-1] == 0:
                remainder.pop()
        return PolyFp(quotient, self.p), PolyFp(remainder, self.p)

def poly_egcd(f: PolyFp, g: PolyFp) -> tuple[PolyFp, PolyFp, PolyFp]:
    """Compute a monic polynomial gcd and Bézout coefficients.

    Pre: ``f`` and ``g`` are polynomials over the same prime field.
    Post: Returns ``(h,s,t)`` such that ``s*f + t*g == h``; nonzero ``h`` is
        monic, and ``h`` is zero when both inputs are zero.
    Raises: ``ValueError`` if the polynomials use different fields.
    Cost: O(d³) field operations for maximum input degree ``d`` using dense
        polynomial arithmetic.
    """
    if f.p != g.p:
        raise ValueError("polynomials must use the same field")
    zero, one = PolyFp([], f.p), PolyFp([1], f.p)
    old_r, r = f, g
    old_s, s = one, zero
    old_t, t = zero, one
    while r.coeffs:
        q, rem = old_r.divmod(r)
        old_r, r = r, rem
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if not old_r.coeffs:
        return old_r, old_s, old_t
    scale = inverse(old_r.coeffs[-1], f.p)
    scalar = PolyFp([scale], f.p)
    return old_r * scalar, old_s * scalar, old_t * scalar


class QuotientRing:
    """Quotient ring ``F_p[X]/(f)`` using canonical remainders."""

    def __init__(self, modulus: PolyFp) -> None:
        """Create the polynomial quotient ring ``F_p[X]/(modulus)``.

        Pre: ``modulus`` is a ``PolyFp`` of positive degree.
        Post: Stores the defining polynomial and its characteristic prime.
        Raises: ``ValueError`` if the modulus has degree below one.
        Cost: O(1).
        """
        if modulus.degree < 1:
            raise ValueError("quotient modulus must have positive degree")
        self.modulus = modulus
        self.p = modulus.p

    def reduce(self, g: PolyFp) -> PolyFp:
        """Return the canonical remainder modulo the defining polynomial.

        Pre: ``g`` is a polynomial over this quotient ring's prime field.
        Post: Returns ``r`` with ``g = q*modulus + r`` and
            ``degree(r) < degree(modulus)`` or ``r == 0``.
        Raises: ``ValueError`` if ``g`` uses another prime field.
        Cost: O(deg(g) * deg(modulus)) field operations.
        """
        if g.p != self.p:
            raise ValueError("polynomial uses another prime field")
        return g.divmod(self.modulus)[1]

    def mul(self, g: PolyFp, h: PolyFp) -> PolyFp:
        """Multiply two representatives in the quotient ring.

        Pre: ``g`` and ``h`` are polynomials over this ring's prime field.
        Post: Returns the canonical remainder of ``g*h`` modulo the modulus.
        Raises: ``ValueError`` if either polynomial uses another prime field.
        Cost: O(d²) field operations for ``d = max(deg(g), deg(h),
            deg(modulus))``.
        """
        return self.reduce(g * h)

    def inverse(self, g: PolyFp) -> PolyFp:
        """Return the multiplicative inverse of a quotient-ring element.

        Pre: ``g`` is a polynomial over this ring's prime field.
        Post: Returns ``h`` such that ``g*h == 1`` modulo the defining polynomial.
        Raises: ``ValueError`` if ``g`` uses another field;
            ``NotInvertibleError`` if ``gcd(g, modulus) != 1``.
        Cost: O(d³) field operations for maximum polynomial degree ``d``.
        """
        if g.p != self.p:
            raise ValueError("polynomial uses another prime field")
        common, coefficient, _ = poly_egcd(g, self.modulus)
        if common.degree != 0 or common.coeffs[0] != 1:
            raise NotInvertibleError(f"polynomial gcd is {common.coeffs}, not 1")
        return self.reduce(coefficient)


def is_irreducible_small(f: PolyFp) -> bool:
    """Test irreducibility by trial division for a small polynomial.

    Pre: ``f`` is a polynomial over a prime field.
    Post: Returns whether ``f`` has positive degree and no monic factor of
        degree at most half its degree.
    Raises: None.
    Cost: O(sum(p**j * d²) for j=1..floor(d/2)), where ``p`` is the field
        size and ``d`` is ``degree(f)``.
    """
    if f.degree <= 0:
        return False
    for degree in range(1, f.degree // 2 + 1):
        for lower in product(range(f.p), repeat=degree):
            divisor = PolyFp((*lower, 1), f.p)
            if not f.divmod(divisor)[1].coeffs:
                return False
    return True


def xtime(a: int) -> int:
    """Multiply byte ``a`` by ``X`` modulo the AES polynomial ``0x11B``.

    Pre: ``a`` is an integer byte in ``0..255``.
    Post: Returns the canonical byte representing ``X*a`` in ``GF(2^8)``.
    Raises: ``ValueError`` if ``a`` is not a byte.
    Cost: O(1) byte operations.
    """
    if not 0 <= a <= 255:
        raise ValueError("a must be a byte")
    shifted = (a << 1) & 0xFF
    return shifted ^ (0x1B if a & 0x80 else 0)


def gf256_mul(a: int, b: int) -> int:
    """Multiply two bytes in AES's field ``GF(256)`` by shift and XOR.

    Pre: ``a`` and ``b`` are integer bytes in ``0..255``.
    Post: Returns their field product as a byte using modulus ``0x11B``.
    Raises: ``ValueError`` if either argument is not a byte.
    Cost: O(8) byte operations.
    """
    if not 0 <= a <= 255 or not 0 <= b <= 255:
        raise ValueError("a and b must be bytes")
    result, multiplicand, multiplier = 0, a, b
    while multiplier:
        if multiplier & 1:
            result ^= multiplicand
        multiplicand = xtime(multiplicand)
        multiplier >>= 1
    return result
