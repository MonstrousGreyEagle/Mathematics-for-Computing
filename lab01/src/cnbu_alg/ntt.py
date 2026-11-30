"""Schoolbook and NTT negacyclic multiplication in Z_17[X]/(X^8+1)."""

from .euclid import inverse
from .modexp import modpow_rl

Q = 17
N = 8
PSI = 3


def _vector(values: list[int]) -> list[int]:
    # Every public operation works with vectors in the quotient ring's fixed
    # dimension.  Reducing here gives canonical representatives in 0..Q-1.
    if len(values) != N:
        raise ValueError("vectors must have exactly 8 coefficients")
    return [value % Q for value in values]


def negacyclic_schoolbook(f: list[int], g: list[int]) -> list[int]:
    """Multiply two vectors in ``Z_17[X]/(X^8+1)`` by convolution.

    Pre: ``f`` and ``g`` each contain exactly eight integer coefficients.
    Post: Returns eight canonical coefficients for the negacyclic product.
    Raises: ``ValueError`` if either vector does not have length eight.
    Cost: O(8²) coefficient operations.
    """
    left, right = _vector(f), _vector(g)
    result = [0] * N
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            degree = i + j
            sign = 1
            if degree >= N:
                # A single wrap is sufficient because input degrees are below
                # eight, so i+j is at most 14.
                degree -= N
                sign = -1
            result[degree] = (result[degree] + sign * a * b) % Q
    return result


def ntt(f: list[int]) -> list[int]:
    """Evaluate a polynomial at the eight roots of ``X^8+1`` in ``Z_17``.

    Pre: ``f`` contains exactly eight integer coefficients.
    Post: Returns eight evaluations at ``PSI**(2*i+1) mod 17``.
    Raises: ``ValueError`` if ``f`` does not have length eight.
    Cost: O(8² log 17) modular operations.
    """
    coefficients = _vector(f)
    values = []
    for i in range(N):
        # Twiddle/root factor for this row of the evaluation matrix.  The
        # exponent 2*i+1 is odd, hence root^N = -1 rather than +1.
        root = modpow_rl(PSI, 2 * i + 1, Q)
        value = 0
        for degree, coefficient in enumerate(coefficients):
            # This is the row-wise dot product with powers of the root; the
            # modulo after every addition keeps the accumulator bounded.
            value = (value + coefficient * modpow_rl(root, degree, Q)) % Q
        values.append(value)
    return values


def intt(values: list[int]) -> list[int]:
    """Invert the eight-point negacyclic NTT over ``Z_17``.

    Pre: ``values`` contains exactly eight integer evaluations.
    Post: Returns the canonical coefficient vector in ``[0,17)^8``.
    Raises: ``ValueError`` if ``values`` does not have length eight.
    Cost: O(8² log 17) modular operations.
    """
    evaluations = _vector(values)
    # The transform matrix is orthogonal up to the factor N; this modular
    # inverse converts the accumulated sum back to a single coefficient.
    inverse_n = inverse(N, Q)
    coefficients = []
    for degree in range(N):
        total = 0
        for i, value in enumerate(evaluations):
            # Recreate the matching root and use its negative degree power.
            # Exponents are reduced modulo 16, the multiplicative order of PSI.
            root = modpow_rl(PSI, 2 * i + 1, Q)
            inverse_power = modpow_rl(root, (16 - degree) % 16, Q)
            total = (total + value * inverse_power) % Q
        coefficients.append((total * inverse_n) % Q)
    return coefficients
