"""Modular exponentiation algorithms and operation traces."""

from dataclasses import dataclass, field


@dataclass
class OpCounter:
    """Collect ``S`` and ``M`` operations."""

    trace: list[str] = field(default_factory=list)

    def sqr(self, x: int, n: int) -> int:
        """Square ``x`` modulo ``n`` and record the operation.

        Pre: ``x`` is an integer and ``n >= 1``.
        Post: Appends ``S`` to the trace and returns ``x*x % n``.
        Raises: ``ValueError`` if ``n < 1``.
        Cost: One modular multiplication.
        """
        # x <- x² mod n.
        if n < 1:
            raise ValueError("n must be positive")
        self.trace.append("S")
        return (x * x) % n

    def mul(self, x: int, y: int, n: int) -> int:
        """Multiply ``x`` and ``y`` modulo ``n`` and record the operation.

        Pre: ``x`` and ``y`` are integers and ``n >= 1``.
        Post: Appends ``M`` to the trace and returns ``x*y % n``.
        Raises: ``ValueError`` if ``n < 1``.
        Cost: One modular multiplication.
        """
        # z <- xy mod n.
        if n < 1:
            raise ValueError("n must be positive")
        self.trace.append("M")
        return (x * y) % n


def _validate(a: int, e: int, n: int) -> None:
    if e < 0:
        raise ValueError("exponent e must be nonnegative")
    if n < 1:
        raise ValueError("modulus n must be positive")


def modpow_rl(a: int, e: int, n: int, ops: OpCounter | None = None) -> int:
    """Compute ``a**e mod n`` by right-to-left repeated squaring.

    Pre: ``a`` and ``e`` are integers, ``e >= 0``, and ``n >= 1``.
    Post: Returns the canonical residue in ``[0,n)``; for ``n == 1`` the
        result is 0. Appends operation symbols to ``ops`` when supplied.
    Raises: ``ValueError`` if ``e < 0`` or ``n < 1``.
    Cost: O(log(e+1)) modular multiplications.
    """
    _validate(a, e, n)
    # Invariant: result · base^exponent ≡ a^e (mod n).
    counter = ops if ops is not None else OpCounter()
    result, base, exponent = 1 % n, a % n, e
    while exponent:
        if exponent & 1:
            result = counter.mul(result, base, n)
        exponent >>= 1
        if exponent:
            base = counter.sqr(base, n)
    return result


def modpow_lr(a: int, e: int, n: int, ops: OpCounter | None = None) -> int:
    """Compute ``a**e mod n`` by left-to-right repeated squaring.

    Pre: ``a`` and ``e`` are integers, ``e >= 0``, and ``n >= 1``.
    Post: Returns the canonical residue in ``[0,n)``; for ``n == 1`` the
        result is 0. Appends operation symbols to ``ops`` when supplied.
    Raises: ``ValueError`` if ``e < 0`` or ``n < 1``.
    Cost: O(log(e+1)) modular multiplications.
    """
    _validate(a, e, n)
    if e == 0:
        return 1 % n
    counter = ops if ops is not None else OpCounter()
    # Prefix invariant: result ≡ a^p (mod n), where p is the processed prefix.
    bits = format(e, "b")
    result, base = a % n, a % n
    for bit in bits[1:]:
        # Append bit: p <- 2p + bit.
        result = counter.sqr(result, n)
        if bit == "1":
            result = counter.mul(result, base, n)
    return result


def modpow_ladder(a: int, e: int, n: int, ops: OpCounter | None = None) -> int:
    """Compute ``a**e mod n`` with the Montgomery ladder.

    Pre: ``a`` and ``e`` are integers, ``e >= 0``, and ``n >= 1``.
    Post: Returns the canonical residue in ``[0,n)``; for ``n == 1`` the
        result is 0. Appends a bit-independent ``M``/``S`` pair per exponent bit.
    Raises: ``ValueError`` if ``e < 0`` or ``n < 1``.
    Cost: O(log(e+1)) modular multiplications.
    """
    _validate(a, e, n)
    if e == 0:
        return 1 % n
    counter = ops if ops is not None else OpCounter()
    # Pair invariant: r0 ≡ a^p and r1 ≡ a^(p+1) (mod n).
    r0, r1 = 1 % n, a % n
    for bit in format(e, "b"):
        product = counter.mul(r0, r1, n)
        if bit == "0":
            # (r0,r1) <- (r0²,r0r1).
            square = counter.sqr(r0, n)
            r0, r1 = square, product
        else:
            # (r0,r1) <- (r0r1,r1²).
            square = counter.sqr(r1, n)
            r0, r1 = product, square
    return r0


def recover_exponent(trace: str) -> int:
    """Decode an exponent from the left-to-right operation trace.

    Pre: ``trace`` is a string containing a valid sequence of ``S`` and ``M``.
    Post: Returns the exponent encoded by the trace; an empty trace denotes 1.
    Raises: ``ValueError`` if a symbol is invalid or the trace is malformed.
    Cost: O(len(trace)) symbol checks.
    """
    if any(symbol not in "SM" for symbol in trace):
        raise ValueError("trace may contain only 'S' and 'M'")
    if not trace:
        return 1
    exponent = 1
    index = 0
    while index < len(trace):
        # Each S[M] group decodes p <- 2p + bit.
        if trace[index] != "S":
            raise ValueError("each lower exponent bit must start with S")
        index += 1
        bit = 0
        if index < len(trace) and trace[index] == "M":
            bit = 1
            index += 1
        exponent = 2 * exponent + bit
    return exponent
