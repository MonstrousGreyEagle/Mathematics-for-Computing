"""Compare norm balls and nearest-neighbour metrics."""
import math, random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:  # Support both ``python -m experiments.b3_unit_balls`` and direct execution.
    from ._common import DATA, FIGURES, write_csv
except ImportError:
    from _common import DATA, FIGURES, write_csv
try:
    from cnbu_la.geometry import nearest
except ModuleNotFoundError as exc:
    if exc.name != 'cnbu_la':
        raise
    # The project uses a src layout; make direct script execution work from a
    # clean checkout without requiring an editable install.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
    from cnbu_la.geometry import nearest


def _disagreement_counts(seed=3):
    """Return deterministic nearest-metric disagreement counts.

    For 1,000 seeded trials, each count is the number of queries whose two
    metrics choose different nearest points; dividing a count by 10 gives its
    percentage.  This measure-only path writes no plots or CSV files.
    """
    rng = random.Random(seed)
    counts={pair:0 for pair in [('1','2'),('2','inf'),('1','inf'),('2','cos')]}
    for _ in range(1000):
        pts={str(i):[rng.uniform(-1,1),rng.uniform(-1,1)] for i in range(5)}
        q=[rng.uniform(-1,1),rng.uniform(-1,1)]
        winners={m:nearest(q,pts,m) for m in ('1','2','inf','cos')}
        for pair in counts: counts[pair]+=winners[pair[0]]!=winners[pair[1]]
    return counts


def _unit_ball_point(theta, p):
    """Parameterize ``|x|^p+|y|^p=1`` by signed powers ``2/p``."""
    exponent = 2 / p
    return (
        math.copysign(abs(math.cos(theta)) ** exponent, math.cos(theta)),
        math.copysign(abs(math.sin(theta)) ** exponent, math.sin(theta)),
    )

def run():
    """Plot norm unit balls and write nearest-metric disagreement rates.

    The boundary of the two-dimensional p-unit ball is parameterized by
    ``x(theta) = sgn(cos(theta))*|cos(theta)|**(2/p)`` and
    ``y(theta) = sgn(sin(theta))*|sin(theta)|**(2/p)``.

    The CSV rates come from ``_disagreement_counts(seed=3)``: each percentage
    is the fraction of 1,000 seeded queries where the named metrics disagree.
    """
    rows=[]
    theta=[2*math.pi*i/500 for i in range(501)]
    fig,ax=plt.subplots()
    for p,label in [(0.5,'p=1/2 (not a norm)'),(1,'L1'),(2,'L2')]:
        boundary=[_unit_ball_point(t,p) for t in theta]
        x=[point[0] for point in boundary]; y=[point[1] for point in boundary]
        ax.plot(x,y,label=label)
    ax.plot([-1,-1,1,1,-1],[-1,1,1,-1,-1],label='L∞'); ax.set(aspect='equal',title='Unit balls'); ax.legend(); fig.savefig(FIGURES/'unit_balls.pdf'); plt.close(fig)
    counts=write_data()
    print('B3 nearest example:',{m:nearest([0,0],{'A':[3,0],'B':[2,2]},m) for m in ('1','2','inf')},counts)

def write_data():
    """Refresh the seeded B.3 CSV without creating or changing figures."""
    counts=_disagreement_counts(seed=3)
    rows=[{'metric_a':a,'metric_b':b,'disagreements':n,'percent':n/10} for (a,b),n in counts.items()]
    write_csv(DATA/'b3_disagreement.csv',['metric_a','metric_b','disagreements','percent'],rows)
    return counts
if __name__=='__main__': run()
