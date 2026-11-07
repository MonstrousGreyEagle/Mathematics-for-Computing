"""Basic row-list matrix operations."""
from .vectors import dot


def shape(A):
    """Return (rows, columns), rejecting ragged input. Raises: ValueError. Cost: O(rows).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    m=len(A); n=len(A[0]) if m else 0
    if any(len(row)!=n for row in A): raise ValueError("ragged matrix")
    return m,n


def transpose(A):
    """Return matrix transpose. Cost: O(mn).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    m,n=shape(A)
    return [[A[i][j] for i in range(m)] for j in range(n)]


def mat_vec(A,x):
    """Return Ax. Pre: columns equal len(x). Raises: ValueError. Cost: O(mn).
Post: Returns the result of the stated operation."""
    if shape(A)[1]!=len(x): raise ValueError("shape mismatch")
    return [dot(row,x) for row in A]


def mat_mul(A,B):
    """Return AB using dot products and transpose. Raises: ValueError on mismatch. Cost: O(mnk).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    m,n=shape(A); n2,k=shape(B)
    if n!=n2: raise ValueError("shape mismatch")
    cols=transpose(B)
    return [[dot(row,col) for col in cols] for row in A]


def mat_add(A,B):
    """Return A+B. Raises: ValueError on mismatch. Cost: O(mn).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if shape(A)!=shape(B): raise ValueError("shape mismatch")
    return [[a+b for a,b in zip(r,s)] for r,s in zip(A,B)]


def mat_scale(c,A):
    """Return cA. Cost: O(mn).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    shape(A); return [[c*x for x in row] for row in A]


def mat_pow(A,k):
    """Return A**k by repeated squaring. Pre: square A, k>=0. Raises: ValueError. Cost: O(n^3 log k).
Post: Returns the result of the stated operation."""
    m,n=shape(A)
    if m!=n or k<0: raise ValueError("requires square matrix and nonnegative exponent")
    result=[[int(i==j) for j in range(n)] for i in range(n)]; base=[row[:] for row in A]
    while k:
        if k&1: result=mat_mul(result,base)
        base=mat_mul(base,base); k//=2
    return result


def matrix_of(T,n):
    """Return the columns T(e_j). Cost: n calls to T.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    cols=[T([int(i==j) for i in range(n)]) for j in range(n)]
    if not cols: return []
    if any(len(c)!=len(cols[0]) for c in cols): raise ValueError("inconsistent transform output")
    return transpose(cols)
