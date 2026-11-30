"""Basic row-list matrix operations."""
from .vectors import dot


def shape(A):
    """Return (rows, columns), rejecting ragged input. Raises: ValueError. Cost: O(rows).
Pre: A is a row-list matrix.
Post: Returns (row_count, column_count)."""
    m=len(A); n=len(A[0]) if m else 0
    if any(len(row)!=n for row in A): raise ValueError("ragged matrix")
    return m,n


def transpose(A):
    """Return transpose ``A^T`` with ``(A^T)_{ji}=A_{ij}``. Cost: O(mn).
Pre: A is rectangular.
Post: Returns A transposed.
Raises: ValueError if A is ragged."""
    m,n=shape(A)
    return [[A[i][j] for i in range(m)] for j in range(n)]


def mat_vec(A,x):
    """Compute ``(Ax)_i = sum_j A_ij x_j`` (row dot products). Cost: O(mn).
Pre: columns equal len(x).
Post: Returns Ax. Raises: ValueError on a shape mismatch."""
    if shape(A)[1]!=len(x): raise ValueError("shape mismatch")
    return [dot(row,x) for row in A]


def mat_mul(A,B):
    """Compute ``(AB)_ij = sum_k A_ik B_kj`` using row-column dot products. Cost: O(mnk).
Pre: A and B are rectangular and A columns equal B rows.
Post: Returns AB using ``dot(row_i(A), column_j(B))``. Raises: ValueError on mismatch."""
    m,n=shape(A); n2,k=shape(B)
    if n!=n2: raise ValueError("shape mismatch")
    cols=transpose(B)
    return [[dot(row,col) for col in cols] for row in A]


def mat_add(A,B):
    """Return A+B. Raises: ValueError on mismatch. Cost: O(mn).
Pre: A and B have identical rectangular shapes.
Post: Returns their entrywise sum."""
    if shape(A)!=shape(B): raise ValueError("shape mismatch")
    return [[a+b for a,b in zip(r,s)] for r,s in zip(A,B)]


def mat_scale(c,A):
    """Return cA. Cost: O(mn).
Pre: A is rectangular and c is a scalar.
Post: Returns cA.
Raises: ValueError if A is ragged."""
    shape(A); return [[c*x for x in row] for row in A]


def mat_pow(A,k):
    """Compute ``A^k`` by repeated squaring, starting from ``I``. Cost: O(n^3 log k).
Pre: A is square and integer k >= 0.
Post: Returns the matrix power ``A^k``. Raises: ValueError for invalid shape or exponent."""
    m,n=shape(A)
    if m!=n or not isinstance(k, int) or isinstance(k, bool) or k<0: raise ValueError("requires square matrix and nonnegative integer exponent")
    result=[[int(i==j) for j in range(n)] for i in range(n)]; base=[row[:] for row in A]
    while k:
        if k&1: result=mat_mul(result,base)
        base=mat_mul(base,base); k//=2
    return result


def matrix_of(T,n):
    """Return the columns T(e_j). Cost: n calls to T.
Pre: n >= 0; T maps each standard basis vector to same-length output.
Post: Returns the matrix whose columns are T(e_j).
Raises: ValueError if T returns inconsistent dimensions."""
    cols=[T([int(i==j) for i in range(n)]) for j in range(n)]
    if not cols: return []
    if any(len(c)!=len(cols[0]) for c in cols): raise ValueError("inconsistent transform output")
    return transpose(cols)
