"""Norms, distances, angles, projections, and similarity."""
import math
from .vectors import dot


def _check(u, v):
    if len(u) != len(v): raise ValueError("vector lengths differ")


def norm1(v):
    """Return the L1 norm. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return sum(abs(x) for x in v)


def norm2(v):
    """Return the Euclidean norm. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return math.sqrt(sum(x*x for x in v))


def norm_inf(v):
    """Return the infinity norm. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return max((abs(x) for x in v), default=0)


def norm_p(v, p):
    """Return the p-norm for p>0. Raises: ValueError if p<=0. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if p <= 0: raise ValueError("p must be positive")
    return sum(abs(x)**p for x in v)**(1/p)


def distance(u, v, p="2"):
    """Return a Minkowski distance. Pre: equal lengths and p in 1,2,inf. Raises: ValueError. Cost: O(n).
Post: Returns the result of the stated operation."""
    _check(u, v); d = [a-b for a,b in zip(u,v)]
    if p == "1": return norm1(d)
    if p == "2": return norm2(d)
    if p == "inf": return norm_inf(d)
    raise ValueError("metric must be '1', '2', or 'inf'")


def cosine_similarity(u, v):
    """Return clipped cosine similarity. Raises: ValueError for unequal or zero vectors. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    _check(u,v); den=norm2(u)*norm2(v)
    if den == 0: raise ValueError("cosine is undefined for a zero vector")
    return max(-1.0, min(1.0, dot(u,v)/den))


def angle_deg(u, v):
    """Return angle in degrees. Raises: ValueError for zero vectors. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    return math.degrees(math.acos(cosine_similarity(u,v)))


def project(u, v):
    """Project u onto v. Raises: ValueError for unequal lengths or zero v. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    _check(u,v); den=dot(v,v)
    if den == 0: raise ValueError("cannot project onto zero vector")
    return [dot(u,v)/den*x for x in v]


def hamming(u, v):
    """Count differing positions (strings/lists) or bits (nonnegative ints). Raises: ValueError on mismatch. Cost: O(n) or O(set bits).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if isinstance(u,int) and isinstance(v,int):
        if u < 0 or v < 0: raise ValueError("integers must be nonnegative")
        return (u ^ v).bit_count()
    _check(u,v); return sum(a != b for a,b in zip(u,v))


def nearest(query, points, metric="2"):
    """Return closest point name under a named metric. Raises: ValueError for invalid metric/zero cosine. Cost: O(points*dimension).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if not points: raise ValueError("points must not be empty")
    if metric == "cos": return max(points, key=lambda k: (cosine_similarity(query, points[k]), k))
    if metric not in ("1","2","inf"): raise ValueError("unknown metric")
    return min(points, key=lambda k: (distance(query, points[k], metric), k))
