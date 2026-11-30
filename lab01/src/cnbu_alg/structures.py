"""Exhaustive finite-carrier axiom checks and classifications."""

from dataclasses import dataclass
from typing import Callable

from ._util import is_prime


@dataclass
class AxiomReport:
    """Axiom results in check order; later checks are false after failure."""

    closure: bool
    associative: bool
    identity: object | None
    inverses: bool
    commutative: bool
    first_failure: str | None
    counterexample: tuple | None


def check_axioms(carrier: list, op: Callable[[object, object], object]) -> AxiomReport:
    """Check a finite carrier's axioms in the specified order.

    Pre: ``carrier`` is a finite list and ``op`` accepts pairs of its elements.
    Post: Returns an ``AxiomReport`` with the first failed axiom and witness,
        or all checked properties when no failure occurs.
    Raises: Any exception raised by ``op`` is propagated.
    Cost: O(|carrier|³) operation calls, dominated by associativity.
    """
    for a in carrier:
        for b in carrier:
            value = op(a, b)
            if value not in carrier:
                # No later axiom is meaningful after closure fails.
                return AxiomReport(False, False, None, False, False, "closure", (a, b))

    for a in carrier:
        for b in carrier:
            for c in carrier:
                if op(op(a, b), c) != op(a, op(b, c)):
                    # Witness: (a*b)*c != a*(b*c).
                    return AxiomReport(True, False, None, False, False, "associativity", (a, b, c))

    # ``None`` may itself be a carrier element, so track presence separately
    # instead of using the identity value as a missing-identity sentinel.
    identity = None
    found_identity = False
    for candidate in carrier:
        if all(op(candidate, a) == a and op(a, candidate) == a for a in carrier):
            identity = candidate
            found_identity = True
            break
    if not found_identity:
        # No two-sided identity exists.
        return AxiomReport(True, True, None, False, False, "identity", None)

    for a in carrier:
        if not any(op(a, b) == identity and op(b, a) == identity for b in carrier):
            # Witness the element lacking a two-sided inverse.
            return AxiomReport(True, True, identity, False, False, "inverses", (a,))

    commutative = True
    counterexample = None
    for a in carrier:
        for b in carrier:
            if op(a, b) != op(b, a):
                commutative = False
                counterexample = (a, b)
                # Retain the first mismatch.
                break
        if not commutative:
            break
    return AxiomReport(True, True, identity, True, commutative, None, counterexample)


def classify_magma(report: AxiomReport) -> str:
    """Return the strongest algebraic classification supported by a report.

    Pre: ``report`` is an ``AxiomReport`` from ``check_axioms``.
    Post: Returns one of ``not closed``, ``magma``, ``semigroup``, ``monoid``,
        ``group``, or ``abelian group``.
    Raises: ``AttributeError`` if ``report`` does not provide the required fields.
    Cost: O(1).
    """
    if not report.closure:
        return "not closed"
    if not report.associative:
        return "magma"
    if report.first_failure == "identity":
        return "semigroup"
    if not report.inverses:
        return "monoid"
    if not report.commutative:
        return "group"
    return "abelian group"


def classify_ring(n: int) -> str:
    """Classify the ring ``Z_n`` by whether its modulus is prime.

    Example (zero divisors): in ``Z_6``, ``[2]_6 ≠ [0]_6`` and
    ``[3]_6 ≠ [0]_6``, but ``[2]_6 · [3]_6 = [6]_6 = [0]_6``.
    Pre: ``n`` is an integer and ``n >= 2``.
    Post: Returns ``field`` for prime ``n`` and ``commutative ring`` otherwise.
        For finite ``Z_n``, integral domain ``⇔`` field.
    Raises: ``ValueError`` if ``n < 2``.
    Cost: O(√n) trial divisions.
    """
    if n < 2:
        raise ValueError("n must be at least 2")
    return "field" if is_prime(n) else "commutative ring"
