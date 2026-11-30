"""Hill-key counts, linearity, diffusion, and known-plaintext recovery.

For each modulus n, compare the brute-force count with ``|GL_2(Z_n)|``.
Hill encryption is ``E(p)=Kp (mod 26)``, so ``E(p+q)=E(p)+E(q)``; changing
one plaintext block affects only its corresponding ciphertext block.
"""
try:
    from ._common import DATA,write_csv
except ImportError:
    from _common import DATA,write_csv
from cnbu_la.modular import count_invertible_2x2,count_gl2_formula
from cnbu_la.hill import encrypt,known_plaintext_attack,to_numbers,to_text

def run():
    """Check counts, test the linearity identity, and recover a key.

Known plaintext blocks satisfy ``C=KP``; an invertible block matrix P gives
``K=CP^{-1} (mod 26)``.
"""
    write_data()
    K=[[3,3],[2,5]]; a=to_numbers(encrypt('MATH',K)); b=to_numbers(encrypt('CODE',K)); print('linearity:',to_text([(x+y)%26 for x,y in zip(a,b)]),encrypt('MATH',K),encrypt('CODE',K))
    print('diffusion:',encrypt('ATTACKATDAWN',K),encrypt('ATTACKATDUWN',K))
    K3=[[6,24,1],[13,16,10],[20,17,15]]
    cipher=encrypt('MATHEMATICSFORCOMPUTING',K3)
    print('3x3:',cipher,'recovered:',known_plaintext_attack('MATHEMATICSFORCOMPUTING',cipher,3))

def write_data():
    """Refresh GL2 count data without printing checkpoints or making figures."""
    rows=[]
    for n in range(2,31):
        brute=count_invertible_2x2(n)
        rows.append({'n':n,'brute_force':brute,'formula':count_gl2_formula(n),'fraction':brute/n**4})
    write_csv(DATA/'gl2_counts.csv',list(rows[0]),rows)
    return rows
if __name__=='__main__': run()
