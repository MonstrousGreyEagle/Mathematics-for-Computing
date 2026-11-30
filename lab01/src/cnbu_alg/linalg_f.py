"""Elementary linear algebra over the prime field F_p."""

from itertools import product

from ._util import is_prime
from .euclid import inverse


def span_Fp(vectors: list[tuple[int, ...]], p: int) -> set[tuple[int, ...]]:
    """Return the span of ``vectors`` over the prime field ``F_p``.

    Pre: ``p`` is prime and all vectors have the same dimension.
    Post: Returns the set of all ``F_p``-linear combinations, with coordinates
        represented modulo ``p``.
    Raises: ``ValueError`` if ``p`` is not prime or vector dimensions differ.
    Cost: O(p^k k d), where ``k`` is the number of vectors and ``d`` their
        dimension.
    """
    # Coefficients modulo a composite number do not form a field.
    if not is_prime(p):
        raise ValueError("p must be prime")
    # Infer the ambient coordinate dimension, with no vectors meaning 0-D.
    dimension = len(vectors[0]) if vectors else 0
    # Every summand must have a coordinate for each position we enumerate.
    if any(len(vector) != dimension for vector in vectors):
        raise ValueError("all vectors must have equal dimension")
    result: set[tuple[int, ...]] = set()
    # Cartesian product visits each possible assignment of field scalars.
    for coefficients in product(range(p), repeat=len(vectors)):
        # Build one linear combination and normalize each coordinate in F_p.
        vector = tuple(
            sum(coefficient * basis[i] for coefficient, basis in zip(coefficients, vectors)) % p
            for i in range(dimension)
        )
        result.add(vector)
    return result


def rank_Fp(rows: list[list[int]], p: int) -> int:
    """Return the matrix rank over the prime field ``F_p``.

    Pre: ``p`` is prime and all rows have the same number of entries.
    Post: Returns the number of pivots in Gaussian elimination over ``F_p``.
    Raises: ``ValueError`` if ``p`` is not prime or the matrix is ragged.
    Cost: O(r c min(r,c)) field operations for an ``r`` by ``c`` matrix.
    """
    # Elimination needs inverses for nonzero pivots, hence p must be prime.
    if not is_prime(p):
        raise ValueError("p must be prime")
    # There are no pivots in an empty matrix.
    if not rows:
        return 0
    width = len(rows[0])
    # Reject ragged input before indexing a presumed common column width.
    if any(len(row) != width for row in rows):
        raise ValueError("matrix rows must have equal length")
    # Work on normalized copies so the caller's matrix is left unchanged.
    matrix = [[entry % p for entry in row] for row in rows]
    pivot_row = 0
    # Search columns from left to right for the next independent direction.
    for column in range(width):
        # A nonzero candidate below the current pivot row can be promoted.
        pivot = next((r for r in range(pivot_row, len(matrix)) if matrix[r][column]), None)
        if pivot is None:
            # No pivot in this column: all remaining entries are zero there.
            continue
        # Put the selected pivot row in the next canonical row position.
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        # Scale by the modular inverse so the pivot entry becomes one.
        scale = inverse(matrix[pivot_row][column], p)
        matrix[pivot_row] = [(value * scale) % p for value in matrix[pivot_row]]
        # Clear this pivot column from every other row (above and below).
        for r in range(len(matrix)):
            if r == pivot_row:
                continue
            factor = matrix[r][column]
            if factor:
                # Subtract factor times the normalized pivot row in F_p.
                matrix[r] = [
                    (value - factor * pivot_value) % p
                    for value, pivot_value in zip(matrix[r], matrix[pivot_row])
                ]
        pivot_row += 1
        # No rows remain available once every row has a pivot.
        if pivot_row == len(matrix):
            break
    return pivot_row
