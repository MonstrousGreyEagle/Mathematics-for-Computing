"""Exact and floating-point linear-system algorithms."""
from dataclasses import dataclass, field
from fractions import Fraction
from .matrices import shape


def _convert(A,exact):
    return [[Fraction(x) for x in row] for row in A] if exact else [[float(x) for x in row] for row in A]


def rref(A,exact=True):
    """Return (reduced row echelon form, pivot columns). Exact uses first nonzero pivot; float uses partial pivoting. Cost: O(mn min(m,n)).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    shape(A); R=_convert(A,exact); m=len(R); n=len(R[0]) if m else 0; pivots=[]; row=0
    eps=1e-12
    for col in range(n):
        candidates=[i for i in range(row,m) if abs(R[i][col])>(0 if exact else eps)]
        if not candidates: continue
        pivot=next((i for i in candidates if R[i][col]!=0),None) if exact else max(candidates,key=lambda i:abs(R[i][col]))
        if pivot is None: continue
        R[row],R[pivot]=R[pivot],R[row]; q=R[row][col]; R[row]=[x/q for x in R[row]]
        for i in range(m):
            if i!=row and abs(R[i][col])>(0 if exact else eps):
                q=R[i][col]; R[i]=[a-q*b for a,b in zip(R[i],R[row])]
        pivots.append(col); row+=1
        if row==m: break
    if not exact: R=[[0.0 if abs(x)<eps else x for x in row] for row in R]
    return R,pivots


def rank(A,exact=True):
    """Return matrix rank. Cost: O(mn min(m,n)).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return len(rref(A,exact)[1])


@dataclass
class Solution:
    """Linear-system status, particular solution, and null-space basis."""
    status: str
    x: list | None = None
    null_basis: list = field(default_factory=list)
    def general(self,ts):
        """Return x + sum(ts_i*n_i). Raises: ValueError for wrong parameter count or no solution. Cost: O(nk).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
        if self.status=="none" or self.x is None: raise ValueError("system has no solution")
        if len(ts)!=len(self.null_basis): raise ValueError("parameter count mismatch")
        return [self.x[j]+sum(ts[i]*self.null_basis[i][j] for i in range(len(ts))) for j in range(len(self.x))]


def _null_from_rref(R,pivots,n):
    free=[j for j in range(n) if j not in pivots]; basis=[]
    for f in free:
        v=[Fraction(0) for _ in range(n)]; v[f]=Fraction(1)
        for i,p in enumerate(pivots): v[p]=-R[i][f]
        basis.append(v)
    return basis


def null_space(A):
    """Return a basis for N(A), one vector per free column. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    n=shape(A)[1]; R,pivots=rref(A); return _null_from_rref(R,pivots,n)


def solve(A,b,exact=True):
    """Solve Ax=b. Return unique/infinite/none, choosing free variables zero. Raises: ValueError on shape mismatch. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    m,n=shape(A)
    if len(b)!=m: raise ValueError("shape mismatch")
    R,pivots=rref([list(row)+[v] for row,v in zip(A,b)],exact)
    for row in R:
        zero_coeffs=all(x==0 for x in row[:n]) if exact else all(abs(x)<1e-12 for x in row[:n])
        nonzero_rhs=row[n]!=0 if exact else abs(row[n])>=1e-12
        if zero_coeffs and nonzero_rhs: return Solution("none")
    coeff_pivots=[p for p in pivots if p<n]
    xp=[Fraction(0) if exact else 0.0 for _ in range(n)]
    for i,p in enumerate(coeff_pivots): xp[p]=R[i][n]
    basis=_null_from_rref(*rref(A,exact),n)
    return Solution("unique" if len(coeff_pivots)==n else "infinite",xp,basis)


def inverse(A,exact=True):
    """Return A inverse by Gauss-Jordan. Raises: ValueError if nonsquare/singular. Cost: O(n^3).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    n,m=shape(A)
    if n!=m: raise ValueError("matrix must be square")
    R,pivots=rref([list(row)+[int(i==j) for j in range(n)] for i,row in enumerate(A)],exact)
    if [p for p in pivots if p<n]!=list(range(n)): raise ValueError("singular matrix")
    return [row[n:] for row in R[:n]]


def det(A):
    """Return exact determinant. Raises: ValueError unless square. Cost: O(n^3).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    n,m=shape(A)
    if n!=m: raise ValueError("matrix must be square")
    R=_convert(A,True); sign=1; result=Fraction(1)
    for col in range(n):
        p=next((i for i in range(col,n) if R[i][col]),None)
        if p is None: return Fraction(0)
        if p!=col: R[p],R[col]=R[col],R[p]; sign=-sign
        q=R[col][col]; result*=q
        for i in range(col+1,n):
            factor=R[i][col]/q
            for j in range(col+1,n): R[i][j]-=factor*R[col][j]
    return sign*result


def is_independent(vectors):
    """Return whether vectors are linearly independent. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if not vectors: return True
    from .matrices import transpose
    return rank(transpose(vectors))==len(vectors)


def in_span(v,vectors):
    """Return whether v belongs to the span. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    from .matrices import transpose
    if not vectors: return all(x==0 for x in v)
    return solve(transpose(vectors),v).status!="none"


def coordinates(v,basis):
    """Return unique coordinates of v in basis. Raises: ValueError when not a basis representation. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if not basis:
        if all(x==0 for x in v): return []
        raise ValueError("coordinates are not unique")
    from .matrices import transpose
    sol=solve(transpose(basis),v)
    if sol.status!="unique": raise ValueError("coordinates are not unique")
    return sol.x


def dependency(vectors):
    """Return a nonzero dependence, or None if independent. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if not vectors: return None
    from .matrices import transpose
    ns=null_space(transpose(vectors)); return ns[0] if ns else None
