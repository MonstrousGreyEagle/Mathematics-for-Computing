"""Compare SHA-256 avalanche with a linear binary map."""
import random, statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:
    from ._common import DATA,FIGURES,write_csv
except ImportError:
    from _common import DATA,FIGURES,write_csv
from cnbu_la.apps.security import avalanche_sha256,linear_hash

def measure():
    """Return reproducible SHA and linear-hash avalanche statistics."""
    # A private generator makes this repeatable without changing caller state.
    rng=random.Random(3)

    # A SHA avalanche score is the Hamming distance between two digests.
    # Across independently generated 56-bit inputs, average output-bit changes.
    samples=[]
    for _ in range(2000):
        data=bytes(rng.randrange(256) for _ in range(7)); bit=rng.randrange(56)
        samples.append(avalanche_sha256(data,bit))

    M=[[rng.randrange(2) for _ in range(56)] for _ in range(256)]
    x=[rng.randrange(2) for _ in range(56)]
    base=linear_hash(M,x)
    lin=[]
    for i in range(56):
        flipped=x[:]; flipped[i]^=1
        changed=linear_hash(M,flipped)
        # h(x+e_i)+h(x) = h(e_i): only column i can affect the difference.
        lin.append(sum(a != b for a,b in zip(base,changed)))
    return {
        'sha_samples': samples,
        'linear_changes': lin,
        'sha_mean': statistics.mean(samples),
        'linear_mean': statistics.mean(lin),
        'cnbu101_bit0': avalanche_sha256(b'CNBU101',0),
    }


def run():
    """Measure SHA-256 and linear-map output changes after input-bit flips."""
    stats=measure()
    samples=stats['sha_samples']; lin=stats['linear_changes']
    rows=[{'hash':'SHA-256','trials':len(samples),'mean_changed_bits':statistics.mean(samples),'output_bits':256},{'hash':'linear map','trials':56,'mean_changed_bits':statistics.mean(lin),'output_bits':256}]
    write_csv(DATA/'avalanche.csv',list(rows[0]),rows)
    fig,ax=plt.subplots(); ax.hist(samples,bins=25); ax.axvline(128,color='red'); ax.set(xlabel='changed digest bits (of 256)',ylabel='count'); fig.savefig(FIGURES/'avalanche.pdf'); plt.close(fig)
    print('sha256 CNBU101 bit 0:',stats['cnbu101_bit0'],'mean 2000 trials:',stats['sha_mean'])

def write_data():
    """Refresh avalanche summary data without creating or changing figures."""
    stats=measure(); samples=stats['sha_samples']; lin=stats['linear_changes']
    rows=[{'hash':'SHA-256','trials':len(samples),'mean_changed_bits':statistics.mean(samples),'output_bits':256},{'hash':'linear map','trials':len(lin),'mean_changed_bits':statistics.mean(lin),'output_bits':256}]
    write_csv(DATA/'avalanche.csv',list(rows[0]),rows)
    return stats
if __name__=='__main__': run()
