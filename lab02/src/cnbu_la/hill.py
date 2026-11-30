"""Hill cipher using column-vector blocks over Z26."""
from .modular import inverse_mod, NotInvertibleError
from .matrices import mat_vec


def clean(text):
    """Keep uppercase A-Z letters. Cost: O(n).
Pre: text is a string.
Post: Returns uppercase A-Z characters only.
Raise: NULL for string input."""
    return ''.join(c for c in text.upper() if 'A'<=c<='Z')


def to_numbers(text):
    """Map cleaned letters by ``A=0, ..., Z=25``. Cost: O(n).
Pre: text is a string.
    Post: Returns the residue sequence ``ord(letter)-ord('A')`` in ``Z_26``.
Raise: NULL for string input."""
    return [ord(c)-65 for c in clean(text)]


def to_text(numbers):
    """Convert residues to uppercase letters. Cost: O(n).
Pre: numbers is a sequence of integer residues.
Post: Returns uppercase letters after reduction modulo 26.
Raises: ValueError if a value cannot convert to int."""
    return ''.join(chr(int(x)%26+65) for x in numbers)


def blocks(numbers,m):
    """Split into m-vectors, padding with X. Raises: ValueError for invalid m. Cost: O(n).
Pre: m is a positive integer and numbers is a sequence.
Post: Partitions into column vectors ``p in Z_26^m``; pads the last block with X=23."""
    if not isinstance(m,int) or isinstance(m,bool) or m<=0: raise ValueError("block size must be a positive integer")
    values=list(numbers); values += [23]*((-len(values))%m)
    return [values[i:i+m] for i in range(0,len(values),m)]


def _transform(text,K):
    """Encrypt blocks by ``c = Kp (mod 26)`` without checking invertibility.

    Each block is a column vector of letter residues; the products are reduced
    modulo 26 and then mapped back to A=0,...,Z=25. Padding is X=23.
    """
    m=len(K)
    if m==0 or any(len(row)!=m for row in K): raise ValueError("key must be square")
    nums=to_numbers(text); out=[]
    for block in blocks(nums,m): out.extend(mat_vec(K,block))
    return to_text(out)


def encrypt(plaintext,K):
    """Encrypt plaintext with an invertible mod-26 key. Raises: NotInvertibleError for unusable keys. Cost: O(m·m! + B·m^2), B blocks.
Pre: K is square and invertible modulo 26.
Post: Returns uppercase text from ``c_j = K p_j (mod 26)``, padding with X=23."""
    inverse_mod(K,26)
    return _transform(plaintext,K)


def decrypt(ciphertext,K):
    """Decrypt ciphertext using K inverse. Raises: NotInvertibleError for unusable keys. Cost: O(m*m! + blocks*m^2).
Pre: K is square and invertible modulo 26; ciphertext length is divisible by key size.
Post: Returns uppercase text from ``p_j = K^{-1} c_j (mod 26)``."""
    m=len(K)
    if m==0 or len(to_numbers(ciphertext))%m: raise ValueError("ciphertext length must be a multiple of key size")
    return _transform(ciphertext,inverse_mod(K,26))


def known_plaintext_attack(plain,cipher,m):
    """Recover an m by m Hill key from consecutive invertible plaintext windows. Raises: ValueError if none. Cost: O(W(m·m! + B·m^2)), W windows and B blocks.
Pre: m > 0; cleaned plaintext/ciphertext lengths agree after X padding to m.
Post: For each window, forms plaintext/ciphertext column matrices ``P,C`` and returns ``K = C P^{-1} (mod 26)`` when ``P`` is invertible."""
    if m<=0: raise ValueError("key size must be positive")
    Pnums=to_numbers(plain); Cnums=to_numbers(cipher)
    if len(Cnums)%m or len(Cnums)!=((len(Pnums)+m-1)//m)*m: raise ValueError("plaintext/ciphertext lengths differ")
    ps=blocks(Pnums,m); cs=blocks(Cnums,m)
    for start in range(len(ps)-m+1):
        P=[[ps[start+j][i] for j in range(m)] for i in range(m)]
        C=[[cs[start+j][i] for j in range(m)] for i in range(m)]
        try: Pinv=inverse_mod(P,26)
        except NotInvertibleError: continue
        from .matrices import mat_mul
        K=[[x%26 for x in row] for row in mat_mul(C,Pinv)]
        if _transform(plain,K)==clean(cipher): return K
    raise ValueError("no invertible known-plaintext window found")
