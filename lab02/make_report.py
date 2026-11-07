"""Insert the source revision and compile the LaTeX lab report."""
from pathlib import Path
import re
import shutil, subprocess

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/'report'
TEX=REPORT/'lab02_report.tex'
PDF=REPORT/'report.pdf'

def main():
    template=TEX.read_text(encoding='utf-8')
    commit=subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=ROOT,text=True).strip()
    template=re.sub(r'(Source commit: \\texttt\{)[^}]+(\})',rf'\g<1>{commit}\g<2>',template)
    TEX.write_text(template,encoding='utf-8')
    tectonic=shutil.which('tectonic') or str(Path.home()/'.local/bin/tectonic')
    subprocess.run([tectonic,'--outdir',str(REPORT),TEX.name],cwd=REPORT,check=True)
    generated=REPORT/'lab02_report.pdf'
    if generated.exists(): generated.replace(PDF)

if __name__=='__main__': main()
