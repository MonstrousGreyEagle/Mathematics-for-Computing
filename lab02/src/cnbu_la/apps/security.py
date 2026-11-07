"""Hamming(7,4), SHA-256 avalanche, and a deliberately linear hash."""
import hashlib
from ..matrices import mat_vec
from ..geometry import hamming

P=[[1,1,0],[1,0,1],[0,1,1],[1,1,1]]
G=[[int(i==j) for j in range(4)]+P[i] for i in range(4)]
H=[[P[j][i] for j in range(4)]+[int(i==j) for j in range(3)] for i in range(3)]


def encode(message):
    """Encode four bits as Hamming(7,4). Raises: ValueError for invalid message. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if len(message)!=4 or any(x not in (0,1) for x in message): raise ValueError("message must contain four bits")
    return [sum(message[i]*G[i][j] for i in range(4))%2 for j in range(7)]


def syndrome(word):
    """Return H word over F2. Raises: ValueError unless length seven bits. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if len(word)!=7 or any(x not in (0,1) for x in word): raise ValueError("word must contain seven bits")
    return [sum(H[i][j]*word[j] for j in range(7))%2 for i in range(3)]


def correct(word):
    """Correct a single-bit error, returning (word, index), or (word,None). Raises: ValueError for invalid word. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    s=syndrome(word); out=list(word)
    if not any(s): return out,None
    for j in range(7):
        if [H[i][j] for i in range(3)]==s: out[j]^=1; return out,j
    return out,None


def decode(word):
    """Correct then return four message bits. Raises: ValueError for invalid word. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    return correct(word)[0][:4]


def avalanche_sha256(data,i):
    """Return output bit changes after flipping data bit i (LSB-first within each byte). Raises: ValueError for bad index. Cost: O(|data|).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    bits=len(data)*8
    if not 0<=i<bits: raise ValueError("bit index out of range")
    altered=bytearray(data); altered[i//8]^=1 << (i%8)
    before=hashlib.sha256(data).digest(); after=hashlib.sha256(altered).digest()
    return sum((a^b).bit_count() for a,b in zip(before,after))


def linear_hash(M,x):
    """Return Mx over F2. Raises: ValueError on shape mismatch/nonbits. Cost: O(rows*columns).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if any(v not in (0,1) for row in M for v in row) or any(v not in (0,1) for v in x): raise ValueError("entries must be bits")
    return [v%2 for v in mat_vec(M,x)]
