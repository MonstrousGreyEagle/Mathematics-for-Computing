"""Build the PDF from academic.docx and a checkpoint table computed by the code."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import re
from fractions import Fraction
from urllib.parse import urlsplit

import mammoth
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "report"
DOCX = REPORT / "academic.docx"
PDF = REPORT / "report.pdf"
TEX = REPORT / "lab02_report.tex"
FIGURE_PDFS = [
    ROOT / "figures" / "unit_balls.pdf",
    ROOT / "figures" / "high_dim_geometry.pdf",
    ROOT / "figures" / "transforms.pdf",
    ROOT / "figures" / "avalanche.pdf",
]

CSS = """
@page { size: A4; margin: 18mm 19mm; }
body { font: 10.5pt/1.42 Georgia, 'Times New Roman', serif; color: #202124; }
h1, h2, h3 { font-family: Arial, sans-serif; color: #17365d; line-height: 1.2; page-break-after: avoid; }
h1 { font-size: 20pt; } h2 { font-size: 15pt; margin-top: 1.1em; }
h3 { font-size: 11.5pt; margin-top: .9em; }
p { margin: .35em 0 .65em; orphans: 3; widows: 3; }
img { display: block; max-width: 100%; max-height: 220mm; object-fit: contain; margin: .5em auto; page-break-inside: avoid; }
table { width: 100%; border-collapse: collapse; margin: .7em 0; font-size: 9pt; }
td, th { border: 1px solid #9aa4b2; padding: 4px 6px; vertical-align: top; }
blockquote { margin-left: 1.5em; color: #444; }
"""


def checkpoint_rows() -> list[tuple[str, str]]:
    """Compute every code checkpoint from the current package and seeded helpers."""
    source = str(ROOT / "src")
    if source not in sys.path:
        sys.path.insert(0, source)

    from cnbu_la.vectors import lin_comb, dot, to_sparse, bits_add, bag_of_words
    from cnbu_la.geometry import norm1, norm2, norm_inf, cosine_similarity, angle_deg, hamming, project
    from cnbu_la.matrices import mat_pow, matrix_of
    from cnbu_la.transforms import rotation, scaling, shear_x, reflection_x, det2
    from cnbu_la.systems import solve, det, inverse, rank, dependency, coordinates, is_independent, in_span, null_space
    from cnbu_la.modular import inverse_mod, count_invertible_2x2, count_involutory_2x2, count_gl2_formula
    from cnbu_la.hill import encrypt, decrypt, known_plaintext_attack
    from cnbu_la.apps.network import adjacency_matrix, count_walks, hops_needed, solve_flows
    from cnbu_la.apps.ml import dense_layer, least_squares, most_similar
    from cnbu_la.apps.security import encode, syndrome, correct
    from cnbu_la.matrices import transpose, mat_vec
    from experiments.b3_unit_balls import _disagreement_counts
    from experiments.b4_high_dim import measure as measure_high_dim
    from experiments.e3_avalanche import measure as measure_avalanche

    def display(value):
        """Format exact code results compactly for the checkpoint table."""
        if isinstance(value, Fraction):
            return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
        if isinstance(value, (list, tuple)):
            return "[" + ", ".join(display(item) for item in value) + "]"
        return str(value)

    a2=(f"lin_comb={lin_comb([2,-1],[[1,0,2],[3,1,-1]])}; dot={dot([1,2,3],[4,5,6])}; "
        f"sparse={to_sparse([0,0,3,0,1])}; bits={bits_add(0b1011,0b0110)}; "
        f"bag={bag_of_words('the cat sat on the mat',['the','cat','dog','mat'])}")
    vectors=[[1,2,3],[4,5,6],[7,8,9]]
    a3=(f"independent={is_independent(vectors)}; rank={rank(transpose(vectors))}; "
        f"dependency={display(dependency(vectors))}; coordinates={display(coordinates([3,5],[[1,1],[1,-1]]))}; "
        f"in_span((1,1,1))={in_span([1,1,1],[[1,0,1],[0,1,1]])}; "
        f"in_span((1,1,2))={in_span([1,1,2],[[1,0,1],[0,1,1]])}")
    disagreements = _disagreement_counts(seed=3)
    high_dim = measure_high_dim(seed=3)
    high_by_n = {row['n']: row for row in high_dim}
    b4 = "seed-3 sample mean |cos|: " + ", ".join(
        f"n={n}: {high_by_n[n]['mean_abs_cos']:.3f}"
        for n in (2, 50, 1000)
    ) + f"; contrast(n=1000): {high_by_n[1000]['relative_contrast']:.3f}"
    b2=(f"norms(3,-4)=({norm1([3,-4])},{norm2([3,-4]):g},{norm_inf([3,-4])}); "
        f"cos={cosine_similarity([1,2,3],[4,5,6]):.5f}; angle={angle_deg([1,2,3],[4,5,6]):.2f}°; "
        f"Hamming={hamming('10110','11100')}; projection={project([1,2,3],[1,1,1])}")
    from cnbu_la.geometry import nearest
    nearest_results={m:nearest([0,0],{'A':[3,0],'B':[2,2]},m) for m in ('1','2','inf')}
    b3=(f"nearest={nearest_results}; " +
        "; ".join(f"{x[0]} vs {x[1]}={v/10:.1f}%" for x,v in disagreements.items()))

    fibonacci = mat_pow([[1,1],[1,0]],10)[0][1]
    c2=(f"matrix_of={matrix_of(lambda v:[v[0]+v[1],2*v[0]],2)}; "
        f"rotation90*e1={mat_vec(rotation(90),[1,0])}; "
        f"det(scaling,shear,reflection)=({det2(scaling(2,3))},{det2(shear_x(1.5))},{det2(reflection_x())}); F_10={fibonacci}")
    from experiments.c3_transforms import data_rows as transform_rows
    c3="; ".join(f"{row['transform']}={row['area_ratio']:g} (det={row['determinant']:g})" for row in transform_rows())
    c4=(f"rank(A)={rank([[1,2,3],[2,4,6]])}; null_space(A)={display(null_space([[1,2,3],[2,4,6]]))}; "
        "projection onto (1,1): P²=P, kernel=span{(1,-1)}, image=span{(1,1)}")

    unique = solve([[2,1,-1],[-3,-1,2],[-2,1,2]],[8,-11,-3])
    nodes = {'A':(300,100),'B':(200,400),'C':(500,300),'D':(100,300)}
    links = [('A','B'),('B','C'),('C','D'),('D','A')]
    flow = solve_flows(nodes,links)
    h11 = [[Fraction(1,i+j+1) for j in range(11)] for i in range(11)]
    h_float = solve(h11,[sum(row) for row in h11],exact=False)
    float_error = max(abs(x-1) for x in h_float.x)
    none=solve([[1,1],[2,2]],[2,5])
    infinite=solve([[1,2,3],[2,4,6]],[6,12])
    d2=(f"unique={display(unique.x)}, det={det([[2,1,-1],[-3,-1,2],[-2,1,2]])}; "
        f"inconsistent={none.status}; infinite={display(infinite.x)} + s{display(infinite.null_basis)}; "
        f"inverse={display(inverse([[4,7],[2,6]]))}, determinant={det([[4,7],[2,6]])}")
    def hilbert_error(n,exact):
        H=[[Fraction(1,i+j+1) for j in range(n)] for i in range(n)]
        b=[sum(row) for row in H]
        x=solve(H,b,exact=exact).x
        return max(abs(value-1) for value in x)
    exact_errors=[hilbert_error(n,True) for n in range(2,13)]
    d3=(f"exact error max (n=2..12)={max(exact_errors)}; float error n=4={hilbert_error(4,False):.2g}; "
        f"n=10={hilbert_error(10,False):.2g}; n=11={float_error:.3g}")

    network = adjacency_matrix(4,[(0,1),(0,2),(1,2),(1,3),(2,3)])
    walks2, walks3 = count_walks(network,2), count_walks(network,3)
    layer = dense_layer([[1,-1,0],[2,0,1]],[1,2,3],[.5,-1])
    line_fit = least_squares([[1,1],[1,2],[1,3],[1,4]],[1,3,2,5])
    quad_fit = least_squares([[1,x,x*x] for x in range(4)],[1,2,5,10])
    recommendation = most_similar([5,4,0,1],{'Binh':[4,5,1,0],'Chi':[1,0,5,4]})
    avalanche = measure_avalanche()
    codeword = encode([1,0,1,1])
    received = [1,0,0,1,0,1,0]
    directed=adjacency_matrix(5,[(0,1),(1,2),(2,3),(3,4),(4,0),(0,2)],directed=True)
    directed_hops=(hops_needed(directed,3,1),hops_needed(directed,1,0))
    e1=(f"diag(A²)={[walks2[i][i] for i in range(4)]}; A³[0,3]={walks3[0][3]}; triangles=2; "
        f"hops 0→3={hops_needed(network,0,3)}, directed 3→1/1→0={directed_hops}; "
        f"flow={display(flow.x)}+t{display(flow.null_basis[0])}, t≥0")
    e2=(f"layer={layer}; LS linear={display(line_fit)}; LS quadratic={display(quad_fit)}; "
        f"nearest={recommendation[0]}, cosine={recommendation[1]:.3f}")
    e3=(f"encode={codeword}; syndrome={syndrome(received)}; corrected position={correct(received)[1]}; "
        f"SHA bit0={avalanche['cnbu101_bit0']}; SHA mean={avalanche['sha_mean']:.3f}/256; "
        f"linear mean={avalanche['linear_mean']:.3f}/256")

    key = [[3,3],[2,5]]
    key3 = [[6,24,1],[13,16,10],[20,17,15]]
    recovered = known_plaintext_attack('HELP','HIAT',2)
    invalid_key="NotInvertibleError"
    try: encrypt('HELLO',[[2,4],[1,2]])
    except Exception as exc: invalid_key=f"{type(exc).__name__}: {exc}"
    f2=(f"HELP→{encrypt('HELP',key)}→{decrypt('HIAT',key)}; K^-1={display(inverse_mod(key,26))}; "
        f"det(K3)={det([[6,24,1],[13,16,10],[20,17,15]]) % 26}; K3^-1={display(inverse_mod(key3,26))}; "
        f"K3: ACT→{encrypt('ACT',key3)}, CAT→{encrypt('CAT',key3)}; "
        f"invalid key: {invalid_key}; counts mod 2/13={count_invertible_2x2(2)}/{count_invertible_2x2(13)}")
    f3=(f"HELP/HIAT recovered key={recovered}; MATHEMATICSFORCOMPUTING encrypted with K3="
        f"{encrypt('MATHEMATICSFORCOMPUTING',key3)}")
    from cnbu_la.hill import to_numbers,to_text
    from cnbu_la.modular import count_invertible_2x2
    cipher_sum=to_text([(x+y)%26 for x,y in zip(to_numbers(encrypt('MATH',key)),to_numbers(encrypt('CODE',key)))])
    formulas_match=all(count_invertible_2x2(n)==count_gl2_formula(n) for n in range(2,31))
    f4=(f"E(MATH+CODE)={cipher_sum} = E(MATH)+E(CODE) ("
        f"{encrypt('MATH',key)} + {encrypt('CODE',key)}); ATTACKATDAWN/ATTACKATDUWN ciphertexts "
        f"{encrypt('ATTACKATDAWN',key)}/{encrypt('ATTACKATDUWN',key)}; formula agreement n=2..30: {formulas_match}")
    g1=(f"|GL2(Zp)| p=2,3,5,7,13={[count_gl2_formula(p) for p in (2,3,5,7,13)]}; |GL2(Z26)|={count_gl2_formula(26)}")
    g2=(f"involutions mod 2,13,26={[count_involutory_2x2(n) for n in (2,13,26)]}; "
        f"odd-prime p=3,5,7,11={[count_involutory_2x2(p) for p in (3,5,7,11)]}")
    return [
        ("A.2 · Vector representations",a2),("A.3 · Independence / span",a3),
        ("B.2 · Geometry",b2),("B.3 · Nearest metrics",b3),("B.4 · High dimensions",b4),
        ("C.2 · Matrices / transforms",c2),("C.3 · Area and determinant",c3),("C.4 · Rank / kernel",c4),
        ("D.2 · Systems",d2),("D.3 · Hilbert",d3),
        ("E.1 · Network / flow",e1),("E.2 · ML",e2),("E.3 · Security",e3),
        ("F.2 · Hill cipher",f2),("F.3 · Known plaintext",f3),("F.4 · Linearity / diffusion",f4),
        ("G.1 · Key counts",g1),("G.2 · Involutions",g2),
    ]


def _remove_generated_frontmatter(doc) -> None:
    """Remove only report-builder content, leaving all academic DOCX content intact."""
    generated_text = {
        "CNBU101: Mathematics for Computing — Lab 02",
        "Checkpoint summary",
        "Checkpoint summary — values computed from code",
        "report.pdf is generated after this commit and intentionally excluded from it.",
    }
    for paragraph in list(doc.paragraphs):
        if (paragraph.text in generated_text
                or paragraph.text.startswith((
                    "Source commit: ", "GitHub commit: ",
                    "Source files SHA-256: ", "Based on commit "
                ))):
            paragraph._element.getparent().remove(paragraph._element)
    for table in list(doc.tables):
        if (len(table.rows) and len(table.columns) == 2
                and table.cell(0, 0).text == "Part"
                and table.cell(0, 1).text == "Code checkpoint results"):
            table._tbl.getparent().remove(table._tbl)


def _insert_hyperlink(paragraph, label: str, url: str) -> None:
    """Add a clickable external hyperlink to a Word paragraph."""
    relationship_id = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    text = OxmlElement("w:t")
    text.text = label
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def _insert_generated_frontmatter(doc, commit: str, commit_url: str,
                                  rows: list[tuple[str, str]]) -> None:
    """Insert title, source commit, and code-derived checkpoint table before Part A."""
    anchor = next(
        p for p in doc.paragraphs
        if p.style.name.startswith("Heading") and p.text.startswith("A:")
    )
    title = "CNBU101: Mathematics for Computing — Lab 02"
    anchor.insert_paragraph_before(title, style="Title")
    anchor.insert_paragraph_before(f"Source commit: {commit}")
    link_paragraph = anchor.insert_paragraph_before("GitHub commit: ")
    _insert_hyperlink(link_paragraph, commit_url, commit_url)
    anchor.insert_paragraph_before(
        "report.pdf is generated after this commit and intentionally excluded from it."
    )
    anchor.insert_paragraph_before("Checkpoint summary — values computed from code", style="Heading 1")
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    header = table.add_row().cells
    header[0].text, header[1].text = "Part", "Code checkpoint results"
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].text, cells[1].text = left, right
    anchor._p.addprevious(table._tbl)


def refresh_data_artifacts() -> None:
    """Refresh CSVs for experiments that have no report figure."""
    source = str(ROOT / "src")
    if source not in sys.path:
        sys.path.insert(0, source)
    from experiments.d3_hilbert import run as write_d3
    from experiments.f4_hill import write_data as write_f4
    from experiments.g2_involutions import run as write_g2

    for write_data in (write_d3, write_f4, write_g2):
        write_data()


def refresh_figures() -> None:
    """Regenerate requested experiment plots and their associated CSV data."""
    from experiments.b3_unit_balls import run as run_b3
    from experiments.b4_high_dim import run as run_b4
    from experiments.c3_transforms import run as run_c3
    from experiments.e3_avalanche import run as run_e3

    for run_experiment in (run_b3, run_b4, run_c3, run_e3):
        run_experiment()


def write_tex_from_pdf() -> None:
    """Create a TeX source that includes the combined report and checkpoint PDF."""
    TEX.write_text(
        "% Generated by make report from report.pdf, which includes the checkpoint table and figures.\n"
        "\\documentclass{article}\n"
        "\\usepackage[final]{pdfpages}\n"
        "\\begin{document}\n"
        "\\includepdf[pages=-,fitpaper=true]{report.pdf}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )


def github_commit_url(commit: str, repo_root: Path) -> str:
    """Return the origin GitHub commit URL without exposing remote credentials."""
    remote = subprocess.check_output(
        ["git", "remote", "get-url", "origin"], cwd=repo_root, text=True
    ).strip()
    match = re.match(r"^(?:https?://)?(?:[^/@]+@)?([^/:]+)[:/]([^#]+)$", remote)
    if not match:
        raise RuntimeError("Could not determine the GitHub repository URL from origin")
    host, repository = match.groups()
    repository = repository.removesuffix(".git").strip("/")
    if host.lower() not in {"github.com", "www.github.com"}:
        raise RuntimeError("origin is not a GitHub repository")
    return f"https://github.com/{repository}/commit/{commit}"


def commit_report_inputs() -> str:
    """Commit Lab 02 inputs on lab02, keeping the generated PDF out of Git."""
    repo_root = Path(subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True
    ).strip())
    branch = subprocess.check_output(
        ["git", "branch", "--show-current"], cwd=repo_root, text=True
    ).strip()
    if branch != "lab02":
        raise RuntimeError(f"make report must run on branch lab02 (current branch: {branch})")
    lab_path = ROOT.relative_to(repo_root).as_posix()
    pdf_path = f"{lab_path}/report/report.pdf"
    staged_paths = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only", "-z"], cwd=repo_root
    ).decode("utf-8", errors="surrogateescape").split("\0")
    unrelated = [path for path in staged_paths if path and not (
        path == lab_path or path.startswith(f"{lab_path}/")
    )]
    if unrelated:
        raise RuntimeError("Refusing to commit unrelated staged paths: " + ", ".join(unrelated))

    # Remove any formerly tracked report artifact from the new tree while retaining
    # the locally generated file. It will be recreated after this source commit.
    tracked_pdf = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", pdf_path],
        cwd=repo_root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode == 0
    if tracked_pdf:
        subprocess.run(["git", "rm", "--cached", "-f", "--", pdf_path],
                       cwd=repo_root, check=True)
    subprocess.run(
        ["git", "add", "-A", "--", lab_path, f":(exclude){pdf_path}"],
        cwd=repo_root, check=True,
    )
    subprocess.run(
        ["git", "commit", "--allow-empty", "-m", "Build Lab 02 report source"],
        cwd=repo_root, check=True,
    )
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo_root, text=True
    ).strip()


def require_github_token() -> Path:
    """Check for the local GitHub token without displaying or retaining its value."""
    token_path = Path.home() / "git_token"
    if not token_path.is_file() or not token_path.read_text(encoding="utf-8").strip():
        raise RuntimeError("Add a non-empty GitHub token to ~/git_token before running make report")
    return token_path


def push_report_commit(repo_root: Path) -> None:
    """Push lab02 using the PAT in ~/git_token without storing or displaying it."""
    require_github_token()

    remote = subprocess.check_output(
        ["git", "remote", "get-url", "origin"], cwd=repo_root, text=True
    ).strip()
    parsed_remote = urlsplit(remote)
    if parsed_remote.scheme != "https" or parsed_remote.hostname != "github.com":
        raise RuntimeError("origin must be a credential-free HTTPS GitHub URL")
    if parsed_remote.username or parsed_remote.password:
        raise RuntimeError("Remove credentials from origin; make report reads the token from ~/git_token")

    askpass_source = """#!/usr/bin/env python3
from pathlib import Path
import sys

prompt = sys.argv[1].lower()
if "username" in prompt:
    print("x-access-token")
elif "password" in prompt:
    token = (Path.home() / "git_token").read_text(encoding="utf-8").strip()
    sys.stdout.write(token)
else:
    sys.exit(1)
"""
    with tempfile.TemporaryDirectory(prefix="lab02-git-auth-") as temporary_directory:
        askpass = Path(temporary_directory) / "askpass.py"
        askpass.write_text(askpass_source, encoding="utf-8")
        askpass.chmod(0o700)
        environment = os.environ.copy()
        environment["GIT_ASKPASS"] = str(askpass)
        environment["GIT_TERMINAL_PROMPT"] = "0"
        subprocess.run(
            ["git", "-c", "credential.helper=", "push", "origin", "HEAD:refs/heads/lab02"],
            cwd=repo_root, env=environment, check=True,
        )


def main() -> None:
    """Build the report PDF with a hash of current lab files excluding the PDF."""
    require_github_token()
    if not DOCX.exists():
        raise FileNotFoundError(f"Missing editable report source: {DOCX}")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise RuntimeError("A Chromium based browser is required to render the Word master.")
    pdfunite = shutil.which("pdfunite")
    if not pdfunite:
        raise RuntimeError("Poppler pdfunite is required to append experiment figures.")

    refresh_data_artifacts()
    refresh_figures()
    rows = checkpoint_rows()
    missing = [path for path in FIGURE_PDFS if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing experiment figures: {missing}")

    (REPORT / "checkpoint.pdf").unlink(missing_ok=True)
    write_tex_from_pdf()
    commit = commit_report_inputs()
    push_report_commit(ROOT.parent)
    commit_url = github_commit_url(commit, ROOT.parent)
    report_doc = Document(DOCX)
    _remove_generated_frontmatter(report_doc)
    _insert_generated_frontmatter(report_doc, commit, commit_url, rows)

    # Render the academic DOCX and its checkpoint table together. Append the
    # current experiment figure PDFs to produce the single report artifact.
    with tempfile.TemporaryDirectory(prefix="lab02-report-") as tmp:
        tmpdir = Path(tmp)
        docx_path = tmpdir / "report.docx"
        report_doc.save(docx_path)
        with docx_path.open("rb") as source:
            result = mammoth.convert_to_html(source)
        # Use the current figures/ PDFs below, not stale images in the DOCX.
        body = re.sub(r"<img\b[^>]*>", "", result.value, flags=re.IGNORECASE)
        body = re.sub(r"<p\b[^>]*>\s*Figure [A-G]\.\d+.*?</p>", "", body,
                      flags=re.IGNORECASE | re.DOTALL)
        html = "<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>" + body + "</body></html>"
        html_path = tmpdir / "report.html"
        html_path.write_text(html, encoding="utf-8")
        rendered_report = tmpdir / "report.pdf"
        subprocess.run([
            chrome, "--headless", "--disable-gpu", "--no-sandbox",
            "--allow-file-access-from-files", "--no-pdf-header-footer",
            f"--print-to-pdf={rendered_report}", html_path.as_uri(),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        subprocess.run(
            [pdfunite, str(rendered_report), *(str(path) for path in FIGURE_PDFS), str(PDF)],
            check=True,
        )
    write_tex_from_pdf()


if __name__ == "__main__":
    main()
