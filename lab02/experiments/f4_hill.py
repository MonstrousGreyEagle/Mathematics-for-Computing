"""Hill-key counts, linearity, diffusion, and known-plaintext recovery."""
from ._common import DATA,write_csv
from cnbu_la.modular import count_invertible_2x2,count_gl2_formula
from cnbu_la.hill import encrypt,known_plaintext_attack,to_numbers,to_text

def run():
    rows=[]
    for n in range(2,31):
        brute=count_invertible_2x2(n)
        rows.append({'n':n,'brute_force':brute,'formula':count_gl2_formula(n),'fraction':brute/n**4})
    write_csv(DATA/'gl2_counts.csv',list(rows[0]),rows)
    K=[[3,3],[2,5]]; a=to_numbers(encrypt('MATH',K)); b=to_numbers(encrypt('CODE',K)); print('linearity:',to_text([(x+y)%26 for x,y in zip(a,b)]),encrypt('MATH',K),encrypt('CODE',K))
    print('diffusion:',encrypt('ATTACKATDAWN',K),encrypt('ATTACKATDUWN',K))
    K3=[[6,24,1],[13,16,10],[20,17,15]]
    cipher=encrypt('MATHEMATICSFORCOMPUTING',K3)
    print('3x3:',cipher,'recovered:',known_plaintext_attack('MATHEMATICSFORCOMPUTING',cipher,3))
if __name__=='__main__': run()
