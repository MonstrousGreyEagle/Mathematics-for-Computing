"""Graph walks and flow conservation as matrix problems."""
from ..matrices import mat_mul
from ..systems import solve


def adjacency_matrix(n,edges,directed=False):
    """Build adjacency matrix ``A`` where ``A_ij`` counts edges ``i→j``. Cost: O(n^2+|E|).
Pre: n >= 0 and every edge endpoint is in range.
Post: Returns the n by n adjacency matrix. Raises: ValueError for invalid endpoints."""
    if n<0: raise ValueError("n must be nonnegative")
    A=[[0]*n for _ in range(n)]
    for u,v in edges:
        if not (0<=u<n and 0<=v<n): raise ValueError("edge endpoint out of range")
        A[u][v]+=1
        if not directed and u!=v: A[v][u]+=1
    return A


def count_walks(A,k):
    """Return A^k, whose entries count length-k walks. Raises: ValueError for invalid power. Cost: O(n^3 log k).
Pre: A is square and k >= 0.
Post: Returns A**k; entry (i,j) counts length-k walks."""
    from ..matrices import mat_pow
    return mat_pow(A,k)


def hops_needed(A,src,dst,max_k=50):
    """Find least k with ``((I+A)^k)[src,dst]>0``; identity steps allow paths of length ≤k. Cost: O(max_k*n^3).
Pre: A is square; src and dst are valid node indices; max_k >= 0.
Post: Returns the smallest hop count up to max_k, or None if unreachable.
Raises: ValueError for nonsquare A, invalid node indices, or invalid max_k."""
    n=len(A)
    if any(len(row)!=n for row in A): raise ValueError("adjacency matrix must be square")
    if not isinstance(max_k,int) or isinstance(max_k,bool) or max_k<0: raise ValueError("max_k must be a nonnegative integer")
    if not (0<=src<n and 0<=dst<n): raise ValueError("node out of range")
    Iplus=[[A[i][j]+int(i==j) for j in range(n)] for i in range(n)]
    P=[[int(i==j) for j in range(n)] for i in range(n)]
    for k in range(max_k+1):
        if P[src][dst]>0: return k
        P=mat_mul(P,Iplus)
    return None


def flow_system(nodes,links):
    """Build ``Bx=b`` with tail/head incidence ``(+1,-1)`` and ``b_i=in_i-out_i``; self-links contribute zero. Cost: O(nodes*links).
Pre: nodes is an iterable or mapping name to (external_in,external_out); links contains (tail,head) pairs.
Post: Returns incidence matrix A and balance vector b for Ax=b.
Raises: ValueError if a link endpoint is unknown."""
    external=nodes if isinstance(nodes,dict) else {name:(0,0) for name in nodes}
    names=list(external); index={name:i for i,name in enumerate(names)}; A=[[0]*len(links) for _ in names]
    for j,(u,v) in enumerate(links):
        if u not in index or v not in index: raise ValueError("unknown node")
        if u != v:
            A[index[u]][j]=1; A[index[v]][j]=-1
    b=[external[name][0]-external[name][1] for name in names]
    return A,b


def solve_flows(nodes,links):
    """Solve the flow conservation system by exact elimination.
Pre: nodes and links satisfy flow_system requirements.
Post: Returns the Solution of the conservation system.
Raises: ValueError for invalid node/link data. Cost: elimination complexity in node count."""
    A,b=flow_system(nodes,links); return solve(A,b)
