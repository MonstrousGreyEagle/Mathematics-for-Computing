"""Matrix arithmetic modulo n."""
import math


class NotInvertibleError(ValueError):
    """Raised when a matrix has no inverse modulo n."""


def det_int(A):
    """Return integer determinant by cofactor expansion. Raises: ValueError unless square. Cost: O(n!).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    n=len(A)
    if any(len(r)!=n for r in A): raise ValueError("matrix must be square")
    if n==0: return 1
    if n==1: return A[0][0]
    return sum((-1)**j*A[0][j]*det_int([row[:j]+row[j+1:] for row in A[1:]]) for j in range(n))


def adjugate(A):
    """Return adjugate matrix. Raises: ValueError unless square. Cost: O(n^2 * n!).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    n=len(A)
    if any(len(r)!=n for r in A): raise ValueError("matrix must be square")
    if n==1: return [[1]]
    return [[(-1)**(i+j)*det_int([row[:i]+row[i+1:] for r,row in enumerate(A) if r!=j]) for j in range(n)] for i in range(n)]


def is_invertible_mod(A,n):
    """Return whether det(A) is a unit mod n. Raises: ValueError for n<=1. Cost: O(size!).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if n<=1: raise ValueError("modulus must exceed one")
    return math.gcd(det_int(A),n)==1


def inverse_mod(A,n):
    """Return A inverse modulo n. Raises: NotInvertibleError with det/gcd. Cost: O(size!).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if n<=1: raise ValueError("modulus must exceed one")
    d=det_int(A); g=math.gcd(d,n)
    if g!=1: raise NotInvertibleError(f"det={d}, gcd(det,n)={g}; matrix is not invertible modulo {n}")
    inv=pow(d,-1,n); return [[(inv*x)%n for x in row] for row in adjugate(A)]


def gauss_jordan_mod(A,n):
    """Naive Gauss-Jordan using unit pivots only. Raises: ValueError if no unit pivot. Cost: O(n^3).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if n<=1: raise ValueError("modulus must exceed one")
    size=len(A)
    if any(len(r)!=size for r in A): raise ValueError("matrix must be square")
    R=[[x%n for x in row]+[int(i==j) for j in range(size)] for i,row in enumerate(A)]
    for c in range(size):
        p=next((i for i in range(c,size) if math.gcd(R[i][c],n)==1),None)
        if p is None: raise ValueError("no unit pivot")
        R[c],R[p]=R[p],R[c]; q=pow(R[c][c],-1,n); R[c]=[(x*q)%n for x in R[c]]
        for i in range(size):
            if i!=c:
                q=R[i][c]; R[i]=[(x-q*y)%n for x,y in zip(R[i],R[c])]
    return [row[size:] for row in R]


def count_invertible_2x2(n):
    """Brute-force invertible 2x2 matrices modulo n. Cost: O(n^4).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if n<=1: raise ValueError("modulus must exceed one")
    return sum(math.gcd((a*d-b*c),n)==1 for a in range(n) for b in range(n) for c in range(n) for d in range(n))


def count_involutory_2x2(n):
    """Brute-force matrices K with K^2=I modulo n. Cost: O(n^4).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if n<=1: raise ValueError("modulus must exceed one")
    return sum((a*a+b*c-1)%n==0 and (a*b+b*d)%n==0 and (c*a+d*c)%n==0 and (c*b+d*d-1)%n==0
               for a in range(n) for b in range(n) for c in range(n) for d in range(n))


def count_gl2_formula(n):
    """Return |GL2(Z_n)| from prime factorization/CRT. Cost: O(sqrt(n)).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if n<=1: raise ValueError("modulus must exceed one")
    rem=n; result=1; p=2
    while p*p<=rem:
        if rem%p==0:
            k=0
            while rem%p==0: rem//=p; k+=1
            result*=p**(4*(k-1))*(p*p-1)*(p*p-p)
        p+=1 if p==2 else 2
    if rem>1: result*=(rem*rem-1)*(rem*rem-rem)
    return result
