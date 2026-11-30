"""Shared deterministic experiment paths and CSV writer."""
import csv
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; FIGURES=ROOT/'figures'
random.seed(3)
DATA.mkdir(exist_ok=True); FIGURES.mkdir(exist_ok=True)

def write_csv(path,fields,rows):
    """Write dictionary rows to a UTF-8 CSV file with LF line endings."""
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader(); w.writerows(rows)
