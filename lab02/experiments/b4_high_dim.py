"""Measure cosine concentration and distance contrast."""
import math, random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ._common import DATA, FIGURES, write_csv

def run():
    rows=[]
    for n in (2,5,10,50,100,500,1000):
        cos=[]; contrasts=[]
        for _ in range(250):
            u=[random.gauss(0,1) for _ in range(n)]; v=[random.gauss(0,1) for _ in range(n)]
            cos.append(abs(sum(a*b for a,b in zip(u,v))/math.sqrt(sum(x*x for x in u)*sum(x*x for x in v))))
            q=[random.random() for _ in range(n)]; ds=[math.dist(q,[random.random() for _ in range(n)]) for _ in range(200)]
            contrasts.append((max(ds)-min(ds))/min(ds))
        rows.append({'n':n,'mean_abs_cos':sum(cos)/len(cos),'theory':math.sqrt(2/(math.pi*n)),'relative_contrast':sum(contrasts)/len(contrasts)})
    write_csv(DATA/'b4_high_dim.csv',list(rows[0]),rows)
    fig,ax=plt.subplots(); ax.plot([r['n'] for r in rows],[r['mean_abs_cos'] for r in rows],'o-',label='measured mean |cos|'); ax.plot([r['n'] for r in rows],[r['theory'] for r in rows],'--',label='sqrt(2/(pi n))'); ax.set_xscale('log'); ax.set_yscale('log'); ax.legend(); ax.set_xlabel('dimension'); ax.set_ylabel('mean |cos|'); fig.savefig(FIGURES/'high_dim_geometry.pdf'); plt.close(fig)
if __name__=='__main__': run()
