"""Linear layers, least squares, and cosine recommendations."""
from ..matrices import mat_vec, transpose, mat_mul
from ..systems import solve
from ..geometry import cosine_similarity


def relu(v):
    """Apply ``ReLU(z)_i = max(0,z_i)`` entrywise. Cost: O(n).
Pre: v is a finite numeric vector.
Post: Returns max(0,x) for every entry.
Raise: NULL for numeric inputs."""
    return [max(0,x) for x in v]


def dense_layer(W,x,b,activation=relu):
    """Return ``activation(Wx+b)``; each output is ``activation(sum_j W_ij x_j+b_i)``. Cost: O(mn).
Pre: W columns equal len(x) and bias length equals W rows.
Post: Returns activation(Wx+b).
Raises: ValueError if W is ragged or dimensions do not match; propagates errors from activation."""
    z=mat_vec(W,x)
    if len(z)!=len(b): raise ValueError("bias length mismatch")
    return activation([a+c for a,c in zip(z,b)])


def least_squares(X,y):
    """Solve ``(X^T X)w=X^T y`` exactly. Cost: O(mn^2+n^3).
Pre: X is m by n, len(y)=m, and X has full column rank.
    Post: Forms the Gram matrix and projected target, then returns their unique solution (the least-squares coefficients).
    Raises: ValueError for shape or rank issues."""
    Xt=transpose(X)
    if len(y)!=len(X): raise ValueError("shape mismatch")
    sol=solve(mat_mul(Xt,X),mat_vec(Xt,y))
    if sol.status!="unique": raise ValueError("normal equations do not have a unique solution")
    return sol.x


def most_similar(target,profiles):
    """Maximize ``(target·p)/(||target||_2||p||_2)`` over candidate profiles. Cost: O(users*features).
Pre: profiles contains candidates only (exclude the query user); vectors have equal length and are nonzero.
Post: Returns the name and cosine of the highest-scoring candidate; ties use the largest name.
Raises: ValueError for no candidates or a zero vector."""
    if not profiles: raise ValueError("profiles must not be empty")
    name=max(profiles,key=lambda k:(cosine_similarity(target,profiles[k]),k))
    return name,cosine_similarity(target,profiles[name])
