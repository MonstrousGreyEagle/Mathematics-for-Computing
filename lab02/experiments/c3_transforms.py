"""Apply plane maps and measure signed-area scaling."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ._common import DATA, FIGURES, write_csv
from cnbu_la.transforms import rotation,scaling,shear_x,reflection_x,projection_onto,det2,apply,signed_area

def run():
    house=[(0,0),(2,0),(2,1.5),(1,2.5),(0,1.5)]
    maps={'rotation 60':rotation(60),'scaling (2,1.5)':scaling(2,1.5),'shear':shear_x(1),'reflection':reflection_x(),'projection':projection_onto([1,1]),'matrix [[1,2],[3,4]]':[[1,2],[3,4]]}
    rows=[]; fig,axs=plt.subplots(2,3,figsize=(9,6))
    for ax,(name,M) in zip(axs.flat,maps.items()):
        image=apply(M,house); closed=house+[house[0]]; imgc=image+[image[0]]
        ax.plot([p[0] for p in closed],[p[1] for p in closed]); ax.plot([p[0] for p in imgc],[p[1] for p in imgc]); ax.set_title(name); ax.axis('equal')
        rows.append({'transform':name,'determinant':det2(M),'area_ratio':signed_area(image)/signed_area(house)})
    fig.tight_layout(); fig.savefig(FIGURES/'transforms.pdf'); plt.close(fig)
    write_csv(DATA/'transforms.csv',list(rows[0]),rows)
if __name__=='__main__': run()
