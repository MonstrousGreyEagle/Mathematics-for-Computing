"""Graph walks and flow conservation as matrix problems."""
from ..matrices import mat_mul
from ..systems import solve


def adjacency_matrix(n,edges,directed=False):
    """Build an n-node adjacency matrix. Raises: ValueError for invalid endpoints. Cost: O(n+|E|).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if n<0: raise ValueError("n must be nonnegative")
    A=[[0]*n for _ in range(n)]
    for u,v in edges:
        if not (0<=u<n and 0<=v<n): raise ValueError("edge endpoint out of range")
        A[u][v]+=1
        if not directed and u!=v: A[v][u]+=1
    return A


def count_walks(A,k):
    """Return A^k, whose entries count length-k walks. Raises: ValueError for invalid power. Cost: O(n^3 log k).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    from ..matrices import mat_pow
    return mat_pow(A,k)


def hops_needed(A,src,dst,max_k=50):
    """Return shortest directed hop count, or None if unreachable. Cost: O(max_k*n^3).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    n=len(A)
    if not (0<=src<n and 0<=dst<n): raise ValueError("node out of range")
    Iplus=[[A[i][j]+int(i==j) for j in range(n)] for i in range(n)]
    P=[[int(i==j) for j in range(n)] for i in range(n)]
    for k in range(max_k+1):
        if P[src][dst]>0: return k
        P=mat_mul(P,Iplus)
    return None


def flow_system(nodes,links):
    """Return incidence equations A x=b for flow-out minus flow-in. Nodes map names to (external in,out), links are (tail,head). Raises: ValueError. Cost: O(nodes*links).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    external=nodes if isinstance(nodes,dict) else {name:(0,0) for name in nodes}
    names=list(external); index={name:i for i,name in enumerate(names)}; A=[[0]*len(links) for _ in names]
    for j,(u,v) in enumerate(links):
        if u not in index or v not in index: raise ValueError("unknown node")
        A[index[u]][j]=1; A[index[v]][j]=-1
    b=[external[name][0]-external[name][1] for name in names]
    return A,b


def solve_flows(nodes,links):
    """Solve the flow conservation system. Cost: elimination complexity.
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    A,b=flow_system(nodes,links); return solve(A,b)
