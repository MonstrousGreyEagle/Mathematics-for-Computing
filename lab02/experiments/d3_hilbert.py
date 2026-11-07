"""Compare exact and floating-point solutions for Hilbert systems."""
from fractions import Fraction
import numpy as np
from ._common import DATA, write_csv
from cnbu_la.systems import solve

def run():
    rows=[]
    for n in range(2,13):
        H=[[Fraction(1,i+j+1) for j in range(n)] for i in range(n)]; b=[sum(row) for row in H]
        exact=solve(H,b).x; hf=np.array(H,dtype=float); bf=np.array(b,dtype=float); xf=solve(H,b,exact=False).x
        rows.append({'n':n,'exact_error':float(max(abs(x-1) for x in exact)),'float_error':float(max(abs(x-1) for x in xf)),'condition':float(np.linalg.cond(hf))})
    write_csv(DATA/'hilbert.csv',list(rows[0]),rows)
if __name__=='__main__': run()
