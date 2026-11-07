"""Compare SHA-256 avalanche with a linear binary map."""
import random, statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ._common import DATA,FIGURES,write_csv
from cnbu_la.apps.security import avalanche_sha256,linear_hash

def run():
    mean=statistics.mean(avalanche_sha256(b'CNBU101',i) for i in range(56))
    # Across independently generated 56-bit inputs, average output-bit changes.
    samples=[]; M=[[random.randrange(2) for _ in range(56)] for _ in range(256)]
    for _ in range(2000):
        data=bytes(random.randrange(256) for _ in range(7)); bit=random.randrange(56)
        samples.append(avalanche_sha256(data,bit))
    lin=[sum(row[i] for row in M) for i in range(56)]
    rows=[{'hash':'SHA-256','trials':len(samples),'mean_changed_bits':statistics.mean(samples),'output_bits':256},{'hash':'linear map','trials':56,'mean_changed_bits':statistics.mean(lin),'output_bits':256}]
    write_csv(DATA/'avalanche.csv',list(rows[0]),rows)
    fig,ax=plt.subplots(); ax.hist(samples,bins=25); ax.axvline(128,color='red'); ax.set(xlabel='changed digest bits (of 256)',ylabel='count'); fig.savefig(FIGURES/'avalanche.pdf'); plt.close(fig)
    print('sha256 CNBU101 bit 0:',avalanche_sha256(b'CNBU101',0),'mean 2000 trials:',statistics.mean(samples))
if __name__=='__main__': run()
