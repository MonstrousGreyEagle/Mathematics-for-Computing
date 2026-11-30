"""Residue classes and the finite ring ℤ/nℤ."""

from dataclasses import dataclass

from .euclid import gcd
from .modexp import modpow_rl


@dataclass(frozen=True, eq=False)
class Residue:
    """Immutable canonical element ``[value]`` of ``Z/modulus``."""

    value: int
    modulus: int

    def __post_init__(self) -> None:
        """Require a valid modulus and normalize the representative.

        Pre: ``value`` and ``modulus`` are integers.
        Post: Stores ``value % modulus`` with ``modulus >= 2``.
        Raises: ``ValueError`` if ``modulus < 2``.
        Cost: O(1) integer remainder operation.
        """
        # Store the canonical representative in 0..modulus-1.
        if self.modulus < 2:
            raise ValueError("modulus must be at least 2")
        object.__setattr__(self, "value", self.value % self.modulus)

    def _same_modulus(self, other: object) -> "Residue":
        """Return a same-modulus operand, ``NotImplemented`` for other types."""
        # Arithmetic requires a common modulus.
        if not isinstance(other, Residue):
            return NotImplemented
        if self.modulus != other.modulus:
            raise ValueError("cannot combine residues with different moduli")
        return other

    def __add__(self, other: object) -> "Residue":
        """Add two residue classes in their common ``Z_n``.

        Pre: ``other`` is a ``Residue`` with the same modulus.
        Post: Returns the canonical class ``[a+b]``.
        Raises: ``ValueError`` for a different modulus; ``TypeError`` may be
            raised by Python if ``other`` has another type.
        Cost: O(1) integer arithmetic.
        """
        # [a]_n + [b]_n = [a+b]_n.
        rhs = self._same_modulus(other)
        if rhs is NotImplemented:
            return NotImplemented
        return Residue(self.value + rhs.value, self.modulus)

    def __sub__(self, other: object) -> "Residue":
        """Subtract two residue classes in their common ``Z_n``.

        Pre: ``other`` is a ``Residue`` with the same modulus.
        Post: Returns the canonical class ``[a-b]``.
        Raises: ``ValueError`` for a different modulus; ``TypeError`` may be
            raised by Python if ``other`` has another type.
        Cost: O(1) integer arithmetic.
        """
        # [a]_n - [b]_n = [a-b]_n.
        rhs = self._same_modulus(other)
        if rhs is NotImplemented:
            return NotImplemented
        return Residue(self.value - rhs.value, self.modulus)

    def __neg__(self) -> "Residue":
        """Return the additive inverse of this residue class.

        Pre: This is a valid ``Residue``.
        Post: Returns the canonical class ``[-a]`` with the same modulus.
        Raises: None.
        Cost: O(1) integer arithmetic.
        """
        # -[a]_n = [-a]_n.
        return Residue(-self.value, self.modulus)

    def __mul__(self, other: object) -> "Residue":
        """Multiply two residue classes in their common ``Z_n``.

        Pre: ``other`` is a ``Residue`` with the same modulus.
        Post: Returns the canonical class ``[a*b]``.
        Raises: ``ValueError`` for a different modulus; ``TypeError`` may be
            raised by Python if ``other`` has another type.
        Cost: O(1) integer arithmetic.
        """
        # [a]_n[b]_n = [ab]_n.
        rhs = self._same_modulus(other)
        if rhs is NotImplemented:
            return NotImplemented
        return Residue(self.value * rhs.value, self.modulus)

    def __pow__(self, exponent: int) -> "Residue":
        """Raise this residue class to a nonnegative integer power.

        Pre: ``exponent`` is an integer with ``exponent >= 0``.
        Post: Returns ``[value**exponent]`` in the same ring.
        Raises: ``ValueError`` if ``exponent < 0``.
        Cost: O(log(exponent+1)) modular multiplications.
        """
        # [a]_n^k = [a^k]_n.
        if exponent < 0:
            raise ValueError("residue powers require a nonnegative exponent")
        return Residue(modpow_rl(self.value, exponent, self.modulus), self.modulus)

    def __eq__(self, other: object) -> bool:
        """Compare residue classes in one ``Z_n``.

        Pre: ``other`` may be any object.
        Post: Returns equality of values when ``other`` is a same-modulus
            residue; returns ``NotImplemented`` for another type.
        Raises: ``ValueError`` if another residue has a different modulus.
        Cost: O(1) integer comparisons.
        """
        # Compare classes only within the same Z_n.
        if not isinstance(other, Residue):
            return NotImplemented
        if self.modulus != other.modulus:
            raise ValueError("cannot compare residues with different moduli")
        return self.value == other.value

    def __hash__(self) -> int:
        """Hash the canonical value and its modulus.

        Pre: This is a valid ``Residue``.
        Post: Equal residue classes have equal hash values.
        Raises: None.
        Cost: O(1) integer hashing.
        """
        # Include modulus so hashes match equality across rings.
        return hash((self.value, self.modulus))


class Zn:
    """Finite ring ``Z/nZ`` with canonical representatives ``0,…,n−1``."""

    def __init__(self, n: int) -> None:
        """Create the finite ring ``Z_n``.

        Pre: ``n`` is an integer with ``n >= 2``.
        Post: Stores the modulus ``n``.
        Raises: ``ValueError`` if ``n < 2``.
        Cost: O(1).
        """
        # Fix the modulus for this ring.
        if n < 2:
            raise ValueError("n must be at least 2")
        self.n = n

    def elements(self) -> list[Residue]:
        """Return all residue classes in canonical order.

        Pre: This is a valid ``Zn`` instance.
        Post: Returns ``[0]`` through ``[n-1]`` as ``Residue`` objects.
        Raises: None.
        Cost: O(n) object construction.
        """
        # Enumerate canonical classes.
        return [Residue(a, self.n) for a in range(self.n)]

    def units(self) -> list[Residue]:
        """Return all nonzero units of ``Z_n``.

        Pre: This is a valid ``Zn`` instance.
        Post: Returns exactly the classes ``[a]`` with ``1 <= a < n`` and
            ``gcd(a,n) == 1``.
        Raises: None.
        Cost: O(n log n) Euclidean steps.
        """
        # Units are exactly nonzero a with gcd(a,n)=1.
        return [Residue(a, self.n) for a in range(1, self.n) if gcd(a, self.n) == 1]

    def zero_divisors(self) -> list[Residue]:
        """Return all nonzero zero divisors of ``Z_n``.

        Pre: This is a valid ``Zn`` instance.
        Post: Returns exactly the classes ``[a]`` with ``1 <= a < n`` and
            ``gcd(a,n) > 1``.
        Raises: None.
        Cost: O(n log n) Euclidean steps.
        """
        # Nonzero zero divisors satisfy gcd(a,n)>1; omit zero.
        return [Residue(a, self.n) for a in range(1, self.n) if gcd(a, self.n) > 1]

    def phi(self) -> int:
        """Return Euler's totient ``phi(n)`` by counting units.

        Pre: This is a valid ``Zn`` instance.
        Post: Returns the number of invertible classes modulo ``n``.
        Raises: None.
        Cost: O(n log n) Euclidean steps through ``units``.
        """
        # φ(n) counts classes coprime to n.
        return len(self.units())

    def cayley_table(self, op: str) -> list[list[int]]:
        """Return the addition or multiplication table for ``Z_n``.

        Pre: ``op`` is ``'+'`` or ``'*'``.
        Post: Returns an ``n`` by ``n`` table of canonical residues.
        Raises: ``ValueError`` if ``op`` is neither ``'+'`` nor ``'*'``.
        Cost: O(n²) arithmetic operations and output entries.
        """
        # Rows and columns use canonical order; entries are integers.
        # Addition table entry: T[a][b] = (a + b) mod n.
        if op == "+":
            return [[(a + b) % self.n for b in range(self.n)] for a in range(self.n)]
        if op == "*":
            # Multiplication table entry: T[a][b] = (a*b) mod n.
            return [[(a * b) % self.n for b in range(self.n)] for a in range(self.n)]
        raise ValueError("op must be '+' or '*'")
