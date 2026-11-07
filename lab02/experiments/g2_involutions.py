"""Count involutory 2x2 keys over selected residue rings."""
from ._common import DATA,write_csv
from cnbu_la.modular import count_involutory_2x2

def run():
    rows=[{'n':n,'involutory_keys':count_involutory_2x2(n)} for n in (2,3,5,7,11,13,26)]
    write_csv(DATA/'involutions.csv',list(rows[0]),rows)
if __name__=='__main__': run()
