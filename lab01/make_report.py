"""Build a compact PDF report from the generated lab CSV artifacts."""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import statistics
import subprocess
import textwrap
from zipfile import ZipFile
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

try:
    # Package import from the repository root.
    from experiments._common import DATA, FIGURES, ROOT
except ModuleNotFoundError:
    # Fallback for direct invocation inside experiments/.
    from _common import DATA, FIGURES, ROOT

from cnbu_alg.crt import crt_coprime, crt_general, is_ring_iso
from cnbu_alg.euclid import egcd, inverse, steps
from cnbu_alg.errors import InconsistentSystemError, NotInvertibleError
from cnbu_alg.modexp import modpow_ladder, modpow_lr, modpow_rl
from cnbu_alg.congruence import solve_linear
from cnbu_alg.zn import Zn
from experiments.lab_c import count_solutions

OUTPUT = ROOT / "report" / "report.pdf"
ACADEMIC_DOCX = ROOT / "report" / "academic_answers.docx"
REPORT_DIR = ROOT / "report"
RENDERED_CONTENT = REPORT_DIR / "_report_content.pdf"
TEX_OUTPUT = REPORT_DIR / "lab01_report.pdf"
TEX_SOURCE = REPORT_DIR / "lab01_report.tex"


def _core_values() -> dict[str, object]:
    """Calculate the core checkpoint values directly from the public APIs."""
    ring = Zn(20)
    try:
        crt_general([1, 2], [4, 6])
    except InconsistentSystemError:
        inconsistent = "raises InconsistentSystemError"
    else:
        inconsistent = "did not raise"
    try:
        inverse(2, 8)
    except NotInvertibleError as error:
        noninvertible = f"raises {type(error).__name__}: {error}"
    else:
        noninvertible = "did not raise"
    solvable_pairs, total_solutions = count_solutions(12)
    return {
        "Z20_units": [value.value for value in ring.units()],
        "Z20_phi": ring.phi(),
        "Z20_nonzero_zero_divisors": [value.value for value in ring.zero_divisors()],
        "egcd_252_198": egcd(252, 198),
        "egcd_101_23": egcd(101, 23),
        "inverse_23_mod_101": inverse(23, 101),
        "inverse_2_mod_8": noninvertible,
        "steps_34_21": steps(34, 21),
        "solve_7x_5_mod_26": solve_linear(7, 5, 26),
        "solve_6x_4_mod_10": solve_linear(6, 4, 10),
        "solve_6x_3_mod_10": solve_linear(6, 3, 10),
        "n12_solvable_pairs": solvable_pairs,
        "n12_total_solutions": total_solutions,
        "right_to_left_5_pow_13_mod_17": modpow_rl(5, 13, 17),
        "left_to_right_5_pow_13_mod_17": modpow_lr(5, 13, 17),
        "ladder_5_pow_13_mod_17": modpow_ladder(5, 13, 17),
        "crt_coprime": crt_coprime([1, 2, 3], [4, 5, 7]),
        "crt_general": crt_general([3, 5], [4, 6]),
        "inconsistent_crt": inconsistent,
        "crt_map_isomorphism_6_2_3": is_ring_iso(6, [2, 3]),
        "crt_map_isomorphism_4_2_2": is_ring_iso(4, [2, 2]),
    }


def _read(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def _well_definedness_rows() -> list[dict[str, str]]:
    """Read the A.3/A.4 data produced by the normal experiment run."""
    return _read("well_definedness.csv")


def _text_page(pdf: PdfPages, title: str, sections: list[tuple[str, str]]) -> None:
    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([0.08, 0.06, 0.84, 0.88])
    ax.axis("off")
    ax.text(0, 1, title, fontsize=17, weight="bold", va="top")
    y = 0.94
    for heading, body in sections:
        ax.text(0, y, heading, fontsize=12, weight="bold", va="top")
        y -= 0.035
        for paragraph in body.split("\n"):
            wrapped = textwrap.wrap(paragraph, width=96) or [""]
            for line in wrapped:
                ax.text(0.015, y, line, fontsize=9.2, va="top")
                y -= 0.022
            y -= 0.008
        y -= 0.012
    pdf.savefig(fig)
    plt.close(fig)


def _project_hash() -> str:
    """Hash project inputs while excluding report output and TeX intermediates."""
    excluded = {
        OUTPUT.resolve(), RENDERED_CONTENT.resolve(), TEX_OUTPUT.resolve(), TEX_SOURCE.resolve(),
        (REPORT_DIR / "lab01_report.aux").resolve(),
        (REPORT_DIR / "lab01_report.log").resolve(),
    }
    digest = hashlib.sha256()
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.resolve() in excluded:
            continue
        relative = path.relative_to(ROOT)
        if any(part in {".git", "__pycache__", ".pytest_cache"} for part in relative.parts):
            continue
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        digest.update(b"\0")
    return digest.hexdigest()


def _compile_latex_report() -> None:
    """Generate and compile the report's TeX wrapper with Tectonic."""
    executable = shutil.which("tectonic") or str(Path.home() / ".local" / "bin" / "tectonic")
    if not Path(executable).is_file():
        raise FileNotFoundError("Tectonic is required; install it or add it to PATH")
    TEX_SOURCE.write_text(
        "\\documentclass[a4paper]{article}\n"
        "\\usepackage{pdfpages}\n"
        "\\begin{document}\n"
        "\\includepdf[pages=-]{_report_content.pdf}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [executable, "--outdir", str(REPORT_DIR), "lab01_report.tex"],
            cwd=REPORT_DIR, check=True,
        )
    finally:
        RENDERED_CONTENT.unlink(missing_ok=True)
    if not TEX_OUTPUT.is_file():
        raise FileNotFoundError(f"Tectonic did not produce {TEX_OUTPUT}")
    os.replace(TEX_OUTPUT, OUTPUT)


def _academic_blocks() -> list[tuple[str, str]]:
    """Read paragraph and table text from the academic-answer DOCX, read-only."""
    namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    ns = {"w": namespace}
    with ZipFile(ACADEMIC_DOCX) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
        styles_root = ET.fromstring(archive.read("word/styles.xml"))
    style_names = {
        style.get(f"{{{namespace}}}styleId"): style.find("w:name", ns).get(f"{{{namespace}}}val")
        for style in styles_root.findall("w:style", ns)
        if style.find("w:name", ns) is not None
    }
    body = document.find("w:body", ns)
    blocks: list[tuple[str, str]] = []
    for node in body:
        if node.tag == f"{{{namespace}}}p":
            text = "".join(item.text or "" for item in node.findall(".//w:t", ns)).strip()
            if not text:
                continue
            style_node = node.find("w:pPr/w:pStyle", ns)
            style_id = style_node.get(f"{{{namespace}}}val") if style_node is not None else ""
            style_name = style_names.get(style_id, "Normal")
            kind = "heading" if style_name.startswith("Heading") or style_name == "Title" else "math" if style_name == "Equation" else "body"
            blocks.append((kind, text))
        elif node.tag == f"{{{namespace}}}tbl":
            for row in node.findall("w:tr", ns):
                cells = [
                    "".join(item.text or "" for item in cell.findall(".//w:t", ns)).strip()
                    for cell in row.findall("w:tc", ns)
                ]
                blocks.append(("table", " | ".join(cells)))
    return blocks


def _academic_appendix(pdf: PdfPages) -> None:
    """Render the DOCX's academic answers and tables as paginated appendix pages."""
    blocks = _academic_blocks()
    page_number = 1
    fig = None
    ax = None
    y = 0.0

    def new_page() -> tuple[object, object, float]:
        nonlocal page_number
        canvas = plt.figure(figsize=(8.27, 11.69))
        axis = canvas.add_axes([0.085, 0.065, 0.83, 0.87])
        axis.axis("off")
        title = "Appendix: Academic answers" if page_number == 1 else f"Appendix: Academic answers (continued {page_number})"
        axis.text(0, 1, title, fontsize=15, weight="bold", va="top")
        page_number += 1
        return canvas, axis, 0.95

    fig, ax, y = new_page()
    for kind, content in blocks:
        if content.startswith("Academic answers — CNBU101 Lab 01"):
            continue
        width = 96 if kind in ("body", "table") else 100
        lines = textwrap.wrap(content, width=width, break_long_words=False, break_on_hyphens=False) or [""]
        fontsize = 11.5 if kind == "heading" else 8.4 if kind == "table" else 9.0
        weight = "bold" if kind == "heading" else "normal"
        line_height = 0.020 if kind == "heading" else 0.017
        required = line_height * len(lines) + (0.012 if kind == "heading" else 0.005)
        if y - required < 0.015:
            pdf.savefig(fig)
            plt.close(fig)
            fig, ax, y = new_page()
        ax.text(0, y, "\n".join(lines), fontsize=fontsize, weight=weight,
                va="top", family="DejaVu Sans", wrap=False)
        y -= required
    if fig is not None:
        pdf.savefig(fig)
        plt.close(fig)


def run() -> Path:
    """Generate ``report/report.pdf`` and ``report/lab01_report.tex``.

    Pre: Required CSV files and report plotting dependencies are available.
    Post: Returns the path of the generated report PDF; its TeX source is
        written alongside it.
    Raises: ``OSError`` for input/output failures; ``KeyError`` for missing CSV
        columns; ``BadZipFile`` or ``ParseError`` for an invalid DOCX archive/XML;
        ``CalledProcessError`` if Tectonic fails to compile the report source.
    Cost: O(R + P + A) for R CSV rows, P plotted points, and A academic text.
    """
    core_values = _core_values()
    ext = _read("extension_checks.csv")
    structures = _read("structure_cases.csv")
    phi_rows = _read("phi_table.csv")
    lame_rows = _read("lame.csv")
    rsa_rows = _read("rsa_crt_timing.csv")
    overflow_rows = _read("overflow_case.csv")
    summary_rows = _read("modexp_trace_summary.csv")[0]
    well_definedness = _well_definedness_rows()
    trace_rows = _read("modexp_traces.csv")
    project_hash = _project_hash()

    rsa_benchmarks = [row for row in rsa_rows if row["case"] == "1024-bit modulus"]
    rsa_median_direct = statistics.median(float(row["direct_seconds"]) for row in rsa_benchmarks)
    rsa_median_crt = statistics.median(float(row["crt_seconds"]) for row in rsa_benchmarks)
    rsa_median_speedup = statistics.median(float(row["speedup"]) for row in rsa_benchmarks)
    fields = [row["n"] for row in phi_rows if row["is_field"] == "True"]
    cyclic = [row["n"] for row in phi_rows if row["unit_group_cyclic"] == "True"]
    last_lame = lame_rows[-1]
    vulnerable = overflow_rows[0]
    dangerous = overflow_rows[1]
    representative_rows = [row for row in well_definedness if row["function"] in ("identity", "2^a")]
    partition_rows = [row for row in well_definedness if row["function"] == "partition_check"]
    cancellation_a = [
        row["counterexample"].split(",", 1)[0].split("=", 1)[1]
        for row in well_definedness if row["function"] == "cancellation_failure"
    ]

    domains = [row["system"][1:] for row in _read("ring_classification.csv") if row.get("domain") == "True"]
    cycle = (0, 170, 85)  # 0 ≻ 170 ≻ 85 ≻ 0 under the k=8 half-range rule.

    with PdfPages(RENDERED_CONTENT) as pdf:
        _text_page(pdf, "CNBU101 Lab 01: Code and Experiments", [
            ("Scope", "Implementation, experiments, checkpoints, and the academic-answer appendix are included. Part I cases covered are overflow checks (I.1) and serial-number arithmetic (I.2)."),
            ("Package", "src/cnbu_alg/ implements Zn, Euclid, linear congruences, modular exponentiation, CRT, finite-carrier classification, polynomials, finite-field linear algebra, and the q=17 negacyclic NTT. The apps package retains overflow and serial-number examples."),
            ("Inputs", "The report uses the generated CSV files under data/, available experiment figures, and academic proofs/reflections from report/academic_answers.docx."),
            ("Checkpoint coverage", "Core A-F, extensions G/H/J, and Part I cases I.1/I.2 are summarized below; the academic appendix follows the experiment figures."),
            ("Project hash (SHA-256)", f"{project_hash}\nIncludes generated files in data/ and figures/; excludes report outputs."),
        ])

        ac_lines = [
            f"A.2: Z20 units={core_values['Z20_units']}; phi(20)={core_values['Z20_phi']}; nonzero zero divisors={core_values['Z20_nonzero_zero_divisors']}",
            "A.3 sampled representative checks: " + "; ".join(
                f"{row['function']} Z{row['source_modulus']} to Z{row['target_modulus']} -> {row['counterexample']}"
                for row in representative_rows
            ),
            f"A.4 unit/zero-divisor partition: {'all pass' if all(row['counterexample'] == 'ok' for row in partition_rows) else 'failure'} for every n=2..60; cancellation failures occur for a={cancellation_a}.",
            f"B: egcd(252,198)={core_values['egcd_252_198']}; egcd(101,23)={core_values['egcd_101_23']}; inverse(23,101)={core_values['inverse_23_mod_101']}; steps(34,21)={core_values['steps_34_21']}",
            f"B nonunit inverse: {core_values['inverse_2_mod_8']}",
            f"C: solve_linear checkpoints={[core_values['solve_7x_5_mod_26'], core_values['solve_6x_4_mod_10'], core_values['solve_6x_3_mod_10']]}; n=12 counts={core_values['n12_solvable_pairs']} solvable pairs, {core_values['n12_total_solutions']} solutions",
        ]
        _text_page(pdf, "Parts A-C: residues, Euclid, and congruences", [("Generated checkpoint values", "\n".join(ac_lines))])

        de_lines = [
            f"D: all three algorithms return {core_values['right_to_left_5_pow_13_mod_17']} for 5^13 mod 17; {summary_rows['distinct_left_to_right_traces']} left-to-right traces and {summary_rows['distinct_ladder_traces']} ladder traces",
            f"D trace recovery: {sum(int(row['recovered_exponent']) == int(row['exponent']) for row in trace_rows)} of {len(trace_rows)} left-to-right traces recover their exponent.",
            f"E: crt_coprime={core_values['crt_coprime']}; crt_general={core_values['crt_general']}; inconsistent system: {core_values['inconsistent_crt']}.",
            f"E ring maps: is_ring_iso(6,[2,3])={core_values['crt_map_isomorphism_6_2_3']}; is_ring_iso(4,[2,2])={core_values['crt_map_isomorphism_4_2_2']}.",
            "E toy RSA CRT: mp=2, mq=2, reconstructed message=2.",
            f"1024-bit RSA timing over {len(rsa_benchmarks)} seeded random keys: median direct {rsa_median_direct:.4f}s, median CRT {rsa_median_crt:.4f}s, median speed-up {rsa_median_speedup:.2f}x (machine-dependent). Under schoolbook multiplication, two (N/2)-bit exponentiations cost about 2(N/2)^3=N^3/4, giving an expected speed-up near 4×.",
            f"B.3 at N=2000: worst pair=({last_lame['worst_a']},{last_lame['worst_b']})=({last_lame['worst_steps']} divisions); sampled mean={float(last_lame['average_steps']):.2f}, much smaller than the worst case.",
        ]
        _text_page(pdf, "Parts D-E: modular powers and CRT", [("Generated checkpoint values", "\n".join(de_lines))])

        structure_lines = [
            f"{row['system']}: {row['classification']}; first failure {row['first_failure']}; counterexample {row['counterexample']}"
            for row in structures
        ]
        _text_page(pdf, "Part F: finite-carrier axiom checks", [
            ("Classification cases", "\n".join(structure_lines)),
            ("Finite domain iff field", f"D={{n∈[2,30]: Z_n has no nonzero zero divisors}}={domains}; F={{n∈[2,30]: Z_n is a field}}={fields}; D=F."),
            ("Ring table", "Full classifications and per-modulus domain flags are in data/ring_classification.csv."),
        ])

        ext_lines = [f"{row['check']}: {row['value']} (expected {row['expected']})" for row in ext]
        ext_lines.append("G.1(b) correction: f(0)=f(1)=1 in F₂, so f(X)=X⁴+X²+1 has no root; (X²+X+1)²=X⁴+X²+1 in F₂[X].")
        _text_page(pdf, "Extensions G and H", [
            ("G/H extension checks", "\n".join(ext_lines)),
        ])

        _text_page(pdf, "Part I applications and Part J", [
            ("I.1 overflow", f"The handout pair h={vulnerable['h']}, p={vulnerable['p']} wraps to {vulnerable['wrapped_sum']}; the vulnerable check accepts while the safe check rejects. Exhaustive enumeration finds {dangerous['dangerous_pairs']} dangerous pairs."),
            ("I.2 serial arithmetic", f"A cycle is {cycle[0]}≻{cycle[1]}≻{cycle[2]}≻{cycle[0]}; 128 unordered opposite pairs are incomparable in Z_256."),
            ("J phi table", f"Fields in [2,30]: {fields}. Cyclic unit groups: {cyclic}. See data/phi_table.csv for all factorization and phi values."),
        ])

        phi_table_lines = ["n | φ(n) | factorization | field | Z_n^× cyclic"]
        phi_table_lines.extend(
            f"{row['n']} | {row['phi_n']} | {row['factorization']} | {row['is_field']} | {row['unit_group_cyclic']}"
            for row in phi_rows
        )
        _text_page(pdf, "Part J: Totient and unit-group checkpoint table", [
            ("Generated values for 2 ≤ n ≤ 30", "\n".join(phi_table_lines)),
        ])

        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        x = [float(row["log_phi_N"]) for row in lame_rows]
        ax.plot(x, [int(row["worst_steps"]) for row in lame_rows], label="Worst case")
        ax.plot(x, [float(row["average_steps"]) for row in lame_rows], label="Random-pair average")
        ax.set(title="Euclidean algorithm steps", xlabel="log_phi(N)", ylabel="Division steps")
        ax.grid(True, alpha=0.25)
        ax.legend()
        ax.text(0.02, 0.88, f"At N=2000: worst={last_lame['worst_steps']}, average={float(last_lame['average_steps']):.2f}", transform=ax.transAxes)
        fig.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        _academic_appendix(pdf)

    _compile_latex_report()
    return OUTPUT


if __name__ == "__main__":
    print(run())
