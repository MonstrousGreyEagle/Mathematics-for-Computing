"""Compare norm balls and nearest-neighbour metrics."""
import math, random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ._common import DATA, FIGURES, write_csv
from cnbu_la.geometry import nearest

def run():
    rows=[]
    theta=[2*math.pi*i/500 for i in range(501)]
    fig,ax=plt.subplots()
    for p,label in [(0.5,'p=1/2 (not a norm)'),(1,'L1'),(2,'L2')]:
        if p==0.5:
            x=[math.copysign(abs(math.cos(t))**2,math.cos(t)) for t in theta]; y=[math.copysign(abs(math.sin(t))**2,math.sin(t)) for t in theta]
        else:
            x=[math.copysign(abs(math.cos(t))**(2/p),math.cos(t)) for t in theta]; y=[math.copysign(abs(math.sin(t))**(2/p),math.sin(t)) for t in theta]
        ax.plot(x,y,label=label)
    ax.plot([-1,-1,1,1,-1],[-1,1,1,-1,-1],label='L∞'); ax.set(aspect='equal',title='Unit balls'); ax.legend(); fig.savefig(FIGURES/'unit_balls.pdf'); plt.close(fig)
    # Fixed-seed comparison, points uniformly sampled from the unit square.
    counts={pair:0 for pair in [('1','2'),('2','inf'),('1','inf'),('2','cos')]}
    for _ in range(1000):
        q=[random.random(),random.random()]
        pts={str(i):[random.random(),random.random()] for i in range(5)}
        winners={m:nearest(q,pts,m) for m in ('1','2','inf','cos')}
        for pair in counts: counts[pair]+=winners[pair[0]]!=winners[pair[1]]
    for (a,b),n in counts.items(): rows.append({'metric_a':a,'metric_b':b,'disagreements':n,'percent':n/10})
    write_csv(DATA/'b3_disagreement.csv',['metric_a','metric_b','disagreements','percent'],rows)
    print('B3 nearest example:',{m:nearest([0,0],{'A':[3,0],'B':[2,2]},m) for m in ('1','2','inf')},counts)
if __name__=='__main__': run()
