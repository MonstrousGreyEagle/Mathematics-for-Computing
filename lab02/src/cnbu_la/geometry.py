"""Norms, distances, angles, projections, and similarity."""
import math
from .vectors import dot


def _check(u, v):
    """Raise ValueError unless u and v have equal lengths."""
    if len(u) != len(v): raise ValueError("vector lengths differ")


def norm1(v):
    """Return the L1 norm. Cost: O(n).
    Pre: v is a finite real vector.
    Post: Returns sum(abs(x) for x in v).
    Raise: NULL."""
    return sum(abs(x) for x in v)


def norm2(v):
    """Return the Euclidean norm ``||v||_2 = sqrt(sum(v_i**2))``. Cost: O(n).
    Pre: v is a finite real vector.
    Post: Squares each coordinate, sums the squares, and takes the square root.
    Raise: NULL."""
    return math.sqrt(sum(x*x for x in v))


def norm_inf(v):
    """Return ``||v||_inf = max_i |v_i|``. Cost: O(n).
    Pre: v is a finite real vector.
    Post: Selects the largest absolute coordinate (0 for empty v).
    Raise: NULL."""
    return max((abs(x) for x in v), default=0)


def norm_p(v, p):
    """Return (sum(abs(x)**p))**(1/p); this is a norm only when p>=1. Raises: ValueError if p<=0. Cost: O(n).
    Pre: v is a finite real vector and p > 0.
    Post: Returns the p-gauge (a quasi-norm for 0<p<1)."""
    if p <= 0: raise ValueError("p must be positive")
    return sum(abs(x)**p for x in v)**(1/p)


def distance(u, v, p="2"):
    """Return ``d_p(u,v)=||u-v||_p`` for p in {1,2,inf}. Cost: O(n).
    Pre: equal lengths and p is "1", "2", or "inf".
    Post: Forms coordinate differences, then sums absolute values, takes the Euclidean square root, or takes the maximum.
    Raises: ValueError on length mismatch or unsupported metric."""
    _check(u, v); d = [a-b for a,b in zip(u,v)]
    if p == "1": return norm1(d)
    if p == "2": return norm2(d)
    if p == "inf": return norm_inf(d)
    raise ValueError("metric must be '1', '2', or 'inf'")


def cosine_similarity(u, v):
    """Return clipped ``(u·v)/(||u||_2 ||v||_2)``. Cost: O(n).
    Pre: u and v have equal length and both are nonzero.
    Post: Divides the dot product by the product of Euclidean norms and clips to [-1,1]; clipping prevents roundoff from invalidating ``acos``.
    Raises: ValueError for unequal lengths or a zero vector."""
    _check(u,v); den=norm2(u)*norm2(v)
    if den == 0: raise ValueError("cosine is undefined for a zero vector")
    return max(-1.0, min(1.0, dot(u,v)/den))


def angle_deg(u, v):
    """Return ``(180/pi) acos(cosine_similarity(u,v))``. Cost: O(n).
    Pre: u and v have equal length and both are nonzero.
    Post: Converts the angle whose cosine is their normalized dot product to degrees.
    Raises: ValueError for unequal lengths or a zero vector."""
    return math.degrees(math.acos(cosine_similarity(u,v)))


def project(u, v):
    """Project u onto v. Raises: ValueError for unequal lengths or zero v. Cost: O(n).
    Pre: u and v have equal length and v is nonzero.
    Post: Returns (u·v)/(v·v) times v."""
    _check(u,v); den=dot(v,v)
    if den == 0: raise ValueError("cannot project onto zero vector")
    return [dot(u,v)/den*x for x in v]


def hamming(u, v):
    """Count differing positions (strings/lists) or bits (nonnegative ints). Raises: ValueError on mismatch. Cost: O(n) or O(bit length).
    Pre: Inputs are equal-length strings/lists or nonnegative integers.
    Post: Returns differing positions, or differing bits for integers."""
    if isinstance(u,int) and isinstance(v,int):
        if u < 0 or v < 0: raise ValueError("integers must be nonnegative")
        return (u ^ v).bit_count()
    _check(u,v); return sum(a != b for a,b in zip(u,v))


def nearest(query, points, metric="2"):
    """Return closest point name under a named metric. Raises: ValueError for invalid metric/zero cosine. Cost: O(points*dimension).
    Pre: points is nonempty; all vectors match query; metric is 1, 2, inf, or cos.
    Post: Returns the closest key (highest cosine for cos); ties use the largest key."""
    if not points: raise ValueError("points must not be empty")
    if metric == "cos": return max(points, key=lambda k: (cosine_similarity(query, points[k]), k))
    if metric not in ("1","2","inf"): raise ValueError("unknown metric")
    distances={k:distance(query,points[k],metric) for k in points}
    best=min(distances.values())
    return max(k for k,value in distances.items() if value==best)
