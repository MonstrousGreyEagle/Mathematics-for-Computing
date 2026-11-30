"""Hamming(7,4), SHA-256 avalanche, and a deliberately linear hash."""
import hashlib
from ..matrices import mat_vec
from ..geometry import hamming

P=[[1,1,0],[1,0,1],[0,1,1],[1,1,1]]
G=[[int(i==j) for j in range(4)]+P[i] for i in range(4)]
H=[[P[j][i] for j in range(4)]+[int(i==j) for j in range(3)] for i in range(3)]


def encode(message):
    """Encode ``m`` as ``c=mG (mod 2)`` in the Hamming(7,4) code. Cost: O(1).
Pre: message contains exactly four bits.
Post: Returns the seven-bit codeword. Raises: ValueError for invalid message."""
    if len(message)!=4 or any(x not in (0,1) for x in message): raise ValueError("message must contain four bits")
    return [sum(message[i]*G[i][j] for i in range(4))%2 for j in range(7)]


def syndrome(word):
    """Compute syndrome ``s_i=sum_j H_ij word_j (mod 2)``. Cost: O(1).
Pre: word contains exactly seven bits.
Post: Returns ``Hw`` over ``F_2``. Raises: ValueError unless length seven bits."""
    if len(word)!=7 or any(x not in (0,1) for x in word): raise ValueError("word must contain seven bits")
    return [sum(H[i][j]*word[j] for j in range(7))%2 for i in range(3)]


def correct(word):
    """Use ``s=Hw``; if ``s`` equals column ``j`` of ``H``, flip bit ``j``. Cost: O(1).
Pre: word contains exactly seven bits.
Post: Returns the corrected word and bit index, or None when syndrome is zero/unrecognized. Raises: ValueError for invalid word."""
    s=syndrome(word); out=list(word)
    if not any(s): return out,None
    for j in range(7):
        if [H[i][j] for i in range(3)]==s: out[j]^=1; return out,j
    return out,None


def decode(word):
    """Correct then return four message bits. Raises: ValueError for invalid word. Cost: O(1).
Pre: word contains exactly seven bits.
Post: Returns the first four bits after single-error correction."""
    return correct(word)[0][:4]


def avalanche_sha256(data,i):
    """Return ``d_H(SHA256(data),SHA256(data⊕e_i))`` (LSB-first bit index). Cost: O(|data|).
Pre: data is bytes and 0 <= i < 8*len(data), with bit indices LSB-first per byte.
Post: Counts differing digest bits via XOR and popcount. Raises: ValueError for bad index."""
    bits=len(data)*8
    if not 0<=i<bits: raise ValueError("bit index out of range")
    altered=bytearray(data); altered[i//8]^=1 << (i%8)
    before=hashlib.sha256(data).digest(); after=hashlib.sha256(altered).digest()
    return sum((a^b).bit_count() for a,b in zip(before,after))


def linear_hash(M,x):
    """Return ``h(x)=Mx`` over ``F_2``; hence ``h(x+e_i)+h(x)=M e_i``, column i. Cost: O(rows*columns).
Pre: M and x are binary-valued and M columns equal len(x).
Post: Returns Mx over F2. Raises: ValueError for nonbits or a shape mismatch."""
    if any(v not in (0,1) for row in M for v in row) or any(v not in (0,1) for v in x): raise ValueError("entries must be bits")
    return [v%2 for v in mat_vec(M,x)]
