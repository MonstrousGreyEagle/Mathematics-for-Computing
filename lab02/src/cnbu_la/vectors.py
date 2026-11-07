"""Dense, sparse, and packed-bit vector operations."""
from collections import Counter


def _same(u, v):
    if len(u) != len(v):
        raise ValueError("vector lengths differ")


def add(u, v):
    """Return u+v. Pre: equal lengths. Raises: ValueError. Cost: O(n).
Post: Returns the result of the stated operation."""
    _same(u, v); return [a + b for a, b in zip(u, v)]


def sub(u, v):
    """Return u-v. Pre: equal lengths. Raises: ValueError. Cost: O(n).
Post: Returns the result of the stated operation."""
    _same(u, v); return [a - b for a, b in zip(u, v)]


def scale(c, v):
    """Return cv. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [c * x for x in v]


def dot(u, v):
    """Return the standard inner product. Pre: equal lengths. Raises: ValueError. Cost: O(n).
Post: Returns the result of the stated operation."""
    _same(u, v); return sum(a * b for a, b in zip(u, v))


def lin_comb(coeffs, vectors):
    """Return the linear combination. Pre: one coefficient per equal-length vector. Raises: ValueError. Cost: O(kn).
Post: Returns the result of the stated operation."""
    if len(coeffs) != len(vectors): raise ValueError("coefficient count differs")
    if not vectors: return []
    n = len(vectors[0])
    if any(len(v) != n for v in vectors): raise ValueError("vector lengths differ")
    return [sum(c * v[i] for c, v in zip(coeffs, vectors)) for i in range(n)]


def to_sparse(v):
    """Return nonzero entries keyed by index. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return {i: x for i, x in enumerate(v) if x != 0}


def from_sparse(s, n):
    """Expand an index mapping to length n. Raises: ValueError for invalid indices/length. Cost: O(n+|s|).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if n < 0 or any(not isinstance(i, int) or i < 0 or i >= n for i in s): raise ValueError("invalid sparse index or length")
    out = [0] * n
    for i, x in s.items(): out[i] = x
    return out


def sparse_dot(s, t):
    """Dot sparse mappings, iterating over the shorter one. Cost: O(min(|s|,|t|)).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if len(s) > len(t): s, t = t, s
    return sum(x * t.get(i, 0) for i, x in s.items())


def bits_add(a, b):
    """Add packed F2 vectors by XOR. Cost: O(1) machine operations / O(bits).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if a < 0 or b < 0: raise ValueError("bit vectors must be nonnegative")
    return a ^ b


def bits_weight(a):
    """Return the Hamming weight of a nonnegative packed bit vector. Cost: O(number of set bits).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if a < 0: raise ValueError("bit vector must be nonnegative")
    return a.bit_count()


def bits_to_list(a, n):
    """Unpack n bits, most-significant bit first. Raises: ValueError for invalid input. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if a < 0 or n < 0 or a >= (1 << n): raise ValueError("integer does not fit n bits")
    return [(a >> (n - 1 - i)) & 1 for i in range(n)]


def list_to_bits(v):
    """Pack a 0/1 list, most-significant bit first. Raises: ValueError for nonbits. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if any(x not in (0, 1) for x in v): raise ValueError("entries must be bits")
    return sum(x << (len(v) - 1 - i) for i, x in enumerate(v))


def one_hot(index, n):
    """Return the length-n standard basis vector. Raises: ValueError for invalid index. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if not 0 <= index < n: raise ValueError("index out of range")
    out = [0] * n; out[index] = 1; return out


def bag_of_words(text, vocabulary):
    """Return lowercase whitespace-token counts in vocabulary order. Cost: O(words+vocabulary).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    counts = Counter(text.lower().split())
    return [counts[word.lower()] for word in vocabulary]
