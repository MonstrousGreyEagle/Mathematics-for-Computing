"""Count involutory 2x2 keys over selected residue rings.

An involution satisfies ``K^2=I (mod n)`` and is automatically invertible,
because K itself is its inverse.
"""
try:
    from ._common import DATA,write_csv
except ImportError:
    from _common import DATA,write_csv
from cnbu_la.modular import count_involutory_2x2

def run():
    """Count all four-entry matrices satisfying ``K^2=I (mod n)``."""
    rows=[{'n':n,'involutory_keys':count_involutory_2x2(n)} for n in (2,3,5,7,11,13,26)]
    write_csv(DATA/'involutions.csv',list(rows[0]),rows)
if __name__=='__main__': run()
