"""Measure high-dimensional cosine concentration and distance contrast.

For non-zero vectors, ``|cos(u,v)| = |u dot v|/(||u||_2 ||v||_2)``.
Distance contrast is ``(dmax-dmin)/dmin``.  For independent isotropic
Gaussian vectors, ``E|cos(u,v)|`` has scale ``sqrt(2/(pi*n))``.  A local
seeded RNG makes this experiment reproducible independently of other runs.
"""
import math
import random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:
    from ._common import DATA, FIGURES, write_csv
except ImportError:
    from _common import DATA, FIGURES, write_csv

DIMENSIONS = (2, 5, 10, 50, 100, 500, 1000)
TRIALS = 250
POINTS = 200


def measure(seed=3, trials=TRIALS, points=POINTS):
    """Return B.4 measurements as rows, using a deterministic local RNG."""
    rng = random.Random(seed)
    rows = []
    for n in DIMENSIONS:
        abs_cosines, contrasts = [], []
        for _ in range(trials):
            u = [rng.gauss(0, 1) for _ in range(n)]
            v = [rng.gauss(0, 1) for _ in range(n)]
            dot = sum(a * b for a, b in zip(u, v))
            nu = math.sqrt(sum(x * x for x in u))
            nv = math.sqrt(sum(x * x for x in v))
            abs_cosines.append(abs(dot) / (nu * nv))
            query = [rng.random() for _ in range(n)]
            distances = [math.dist(query, [rng.random() for _ in range(n)])
                         for _ in range(points)]
            dmin, dmax = min(distances), max(distances)
            contrasts.append((dmax - dmin) / dmin)
        rows.append({'n': n, 'mean_abs_cos': sum(abs_cosines) / trials,
                     'theory': math.sqrt(2 / (math.pi * n)),
                     'relative_contrast': sum(contrasts) / trials})
    return rows


def run():
    """Write the B.4 data and figure."""
    rows = write_data()
    fig, ax = plt.subplots()
    ax.plot([r['n'] for r in rows], [r['mean_abs_cos'] for r in rows],
            'o-', label='measured mean |cos|')
    ax.plot([r['n'] for r in rows], [r['theory'] for r in rows], '--',
            label='sqrt(2/(pi n))')
    ax.set_xscale('log'); ax.set_yscale('log'); ax.legend()
    ax.set_xlabel('dimension'); ax.set_ylabel('mean |cos|')
    fig.savefig(FIGURES / 'high_dim_geometry.pdf'); plt.close(fig)

def write_data():
    """Refresh seeded B.4 measurements without creating or changing figures."""
    rows = measure(seed=3)
    write_csv(DATA / 'b4_high_dim.csv', list(rows[0]), rows)
    return rows


if __name__ == '__main__':
    run()
