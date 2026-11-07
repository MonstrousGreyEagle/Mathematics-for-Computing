"""Linear layers, least squares, and cosine recommendations."""
from ..matrices import mat_vec, transpose, mat_mul
from ..systems import solve
from ..geometry import cosine_similarity


def relu(v):
    """Apply ReLU entrywise. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [max(0,x) for x in v]


def dense_layer(W,x,b,activation=relu):
    """Return activation(Wx+b). Raises: ValueError on shape mismatch. Cost: O(mn).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    z=mat_vec(W,x)
    if len(z)!=len(b): raise ValueError("bias length mismatch")
    return activation([a+c for a,c in zip(z,b)])


def least_squares(X,y):
    """Solve normal equations exactly. Raises: ValueError for shape/rank issues. Cost: O(mn^2+n^3).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    Xt=transpose(X)
    if len(y)!=len(X): raise ValueError("shape mismatch")
    sol=solve(mat_mul(Xt,X),mat_vec(Xt,y))
    if sol.status!="unique": raise ValueError("normal equations do not have a unique solution")
    return sol.x


def most_similar(target,profiles):
    """Return (best name, cosine) among profiles. Raises: ValueError for no profiles/zero vectors. Cost: O(users*features).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if not profiles: raise ValueError("profiles must not be empty")
    name=max(profiles,key=lambda k:(cosine_similarity(target,profiles[k]),k))
    return name,cosine_similarity(target,profiles[name])
