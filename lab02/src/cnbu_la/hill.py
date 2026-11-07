"""Hill cipher using column-vector blocks over Z26."""
from .modular import inverse_mod, NotInvertibleError
from .matrices import mat_vec


def clean(text):
    """Keep uppercase A-Z letters. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return ''.join(c for c in text.upper() if 'A'<=c<='Z')


def to_numbers(text):
    """Convert letters to 0..25. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [ord(c)-65 for c in clean(text)]


def to_text(numbers):
    """Convert residues to uppercase letters. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return ''.join(chr(int(x)%26+65) for x in numbers)


def blocks(numbers,m):
    """Split into m-vectors, padding with X. Raises: ValueError for invalid m. Cost: O(n).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if m<=0: raise ValueError("block size must be positive")
    values=list(numbers); values += [23]*((-len(values))%m)
    return [values[i:i+m] for i in range(0,len(values),m)]


def _transform(text,K):
    m=len(K)
    if m==0 or any(len(row)!=m for row in K): raise ValueError("key must be square")
    nums=to_numbers(text); out=[]
    for block in blocks(nums,m): out.extend(mat_vec(K,block))
    return to_text(out)


def encrypt(plaintext,K):
    """Encrypt plaintext with an invertible mod-26 key. Raises: NotInvertibleError for unusable keys. Cost: O(blocks*m^2).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    inverse_mod(K,26)
    return _transform(plaintext,K)


def decrypt(ciphertext,K):
    """Decrypt ciphertext using K inverse. Raises: NotInvertibleError for unusable keys. Cost: O(m! + blocks*m^2).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    m=len(K)
    if m==0 or len(to_numbers(ciphertext))%m: raise ValueError("ciphertext length must be a multiple of key size")
    return _transform(ciphertext,inverse_mod(K,26))


def known_plaintext_attack(plain,cipher,m):
    """Recover an m by m Hill key from consecutive invertible plaintext windows. Raises: ValueError if none. Cost: O(windows*m!).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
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
