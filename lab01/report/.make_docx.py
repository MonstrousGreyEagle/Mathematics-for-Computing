from __future__ import annotations

import csv
from pathlib import Path
import re
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
except ModuleNotFoundError as exc:
    # Keep the script importable so that its data/LaTeX helpers remain usable
    # in environments that do not include the optional DOCX writer dependency.
    Document = None
    DOCX_IMPORT_ERROR = exc
else:
    DOCX_IMPORT_ERROR = None


ROOT = Path(__file__).resolve().parents[1]
REPORT_TEX = ROOT / "report" / "lab01_report.tex"
OUTPUT = ROOT / "report.docx"
FIGURE_DIR = Path(tempfile.gettempdir()) / "lab01-docx-figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def make_figures() -> dict[str, Path]:
    """Read experiment CSV files, render their charts, and return image paths."""
    # Parse the Euclidean algorithm measurements used by the first chart.
    with (ROOT / "data" / "lame.csv").open(newline="", encoding="utf-8") as stream:
        lame = list(csv.DictReader(stream))
    x = [float(row["log_phi_N"]) for row in lame]
    # Plot worst-case and sampled-average division counts against log_phi(N).
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(x, [float(row["worst_steps"]) for row in lame], marker=".",
            linewidth=1.2, markersize=3, label="Worst case (Fibonacci pairs)")
    ax.plot(x, [float(row["average_steps_sample_5000"]) for row in lame], marker=".",
            linewidth=1.2, markersize=3, label="Random-pair average (5,000 samples)")
    ax.set(title="Euclidean algorithm steps", xlabel="log_phi(N)", ylabel="Division steps")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    lame_png = FIGURE_DIR / "lame.png"
    fig.savefig(lame_png, dpi=180)
    plt.close(fig)

    # Parse key-remapping simulation results and omit the lecture reference row.
    with (ROOT / "data" / "chash_movement.csv").open(newline="", encoding="utf-8") as stream:
        movement = list(csv.DictReader(stream))
    simulation = [row for row in movement if row["seed"] != "lecture"]
    # Compare the distributions of moved-key fractions for both assignments.
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.hist([float(row["consistent_fraction"]) for row in simulation],
            bins=15, alpha=0.62, label="Consistent hash")
    ax.hist([float(row["naive_fraction"]) for row in simulation],
            bins=15, alpha=0.62, label="Naive modulo assignment")
    ax.set(title="Key remapping after adding one server",
           xlabel="Fraction of keys moved", ylabel="Trials")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    chash_png = FIGURE_DIR / "chash.png"
    fig.savefig(chash_png, dpi=180)
    plt.close(fig)
    return {"lame": lame_png, "chash": chash_png}


SUBSCRIPT = str.maketrans("0123456789+-=()", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎")
SUPERSCRIPT = str.maketrans("0123456789+-=()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾")


def _script_chars(value: str, table) -> str | None:
    """Convert a numeric/operator token to Unicode subscript or superscript."""
    if value and all(char in "0123456789+-=()" for char in value):
        return value.translate(table)
    return None


def math_to_text(value: str) -> str:
    """Translate the report's limited LaTeX math syntax into readable Unicode."""
    value = value.replace(r"\mathbb{Z}", "ℤ").replace(r"\mathbb Z", "ℤ")
    value = value.replace(r"\mathbb{F}", "𝔽").replace(r"\mathbb F", "𝔽")
    value = re.sub(r"\\operatorname\{([^{}]+)\}", r"\1", value)
    value = re.sub(r"\\mathrm\{([^{}]+)\}", r"\1", value)
    value = re.sub(r"\\text\{([^{}]+)\}", r"\1", value)
    value = value.replace(r"\varphi", "φ").replace(r"\phi", "φ")
    value = value.replace(r"\gcd", "gcd").replace(r"\times", "×")
    value = value.replace(r"\cdot", "·").replace(r"\bmod", " mod ")
    value = value.replace(r"\in", "∈").replace(r"\le", "≤")
    value = value.replace(r"\ge", "≥").replace(r"\neq", "≠")
    value = value.replace(r"\to", "→").replace(r"\setminus", "∖")
    value = value.replace(r"\{", "{").replace(r"\}", "}")
    value = value.replace(r"\,", "").replace(r"\;", " ")
    value = value.replace(r"\quad", " ").replace(r"\left", "").replace(r"\right", "")

    def braced_script(match: re.Match[str], table, sup: bool = False) -> str:
        """Format a braced exponent/subscript, falling back to caret/underscore."""
        content = match.group(1)
        if sup and content == r"\times":
            return "ˣ"
        converted = _script_chars(content, table)
        if converted is not None:
            return converted
        return ("^" if sup else "_") + content

    value = re.sub(r"\^\{([^{}]+)\}", lambda m: braced_script(m, SUPERSCRIPT, True), value)
    value = re.sub(r"_\{([^{}]+)\}", lambda m: braced_script(m, SUBSCRIPT), value)

    def single_script(match: re.Match[str], table, sup: bool = False) -> str:
        """Format a one-character exponent/subscript token."""
        char = match.group(1)
        if sup and char == "x":
            return "ˣ"
        converted = _script_chars(char, table)
        if converted is not None:
            return converted
        return ("^" if sup else "_") + char

    value = re.sub(r"\^([0-9+\-=()])", lambda m: single_script(m, SUPERSCRIPT, True), value)
    value = re.sub(r"_([0-9])", lambda m: single_script(m, SUBSCRIPT), value)
    value = value.replace(r"\textasciicircum", "^")
    return value


RICH_TOKEN = re.compile(r"\\texttt\{([^{}]*)\}|\\textbf\{([^{}]*)\}|\$([^$]+)\$")


def plain_tex(value: str) -> str:
    """Remove the small set of escaped text characters used in the source."""
    return (value.replace(r"\_", "_").replace(r"\&", "&")
            .replace(r"\%", "%").replace(r"\$", "$"))


def add_rich_paragraph(document: Document, value: str, style: str | None = None):
    """Append one source paragraph while preserving code, bold, and math runs."""
    # Normalize source spacing and discard a LaTeX paragraph alignment command.
    value = re.sub(r"\\noindent\s*", "", value)
    value = " ".join(value.split())
    paragraph = document.add_paragraph(style=style)
    position = 0
    # Emit plain text between recognized rich-text tokens.
    for match in RICH_TOKEN.finditer(value):
        if match.start() > position:
            paragraph.add_run(plain_tex(value[position:match.start()]))
        if match.group(1) is not None:
            run = paragraph.add_run(plain_tex(match.group(1)))
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        elif match.group(2) is not None:
            run = paragraph.add_run(plain_tex(match.group(2)))
            run.bold = True
        else:
            run = paragraph.add_run(math_to_text(match.group(3)))
            run.font.name = "Cambria Math"
        position = match.end()
    if position < len(value):
        paragraph.add_run(plain_tex(value[position:]))
    return paragraph


def set_page_number(paragraph) -> None:
    """Insert a centered Word PAGE field into a footer paragraph."""
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)


def main() -> None:
    """Build the DOCX report from the LaTeX source and generated figures."""
    if DOCX_IMPORT_ERROR is not None:
        raise SystemExit(
            "DOCX generation requires the 'python-docx' package. "
            "Install it in the active Python environment and rerun this script."
        ) from DOCX_IMPORT_ERROR
    figures = make_figures()
    # Read document metadata and body content from the LaTeX report.
    source = REPORT_TEX.read_text(encoding="utf-8")
    title = re.search(r"\\title\{([^}]+)\}", source).group(1)
    author = re.search(r"\\author\{([^}]+)\}", source).group(1)
    date = re.search(r"\\date\{([^}]+)\}", source).group(1)
    body = source.split(r"\begin{document}", 1)[1].split(r"\end{document}", 1)[0]
    body = re.sub(r"\\maketitle", "", body)

    image_lookup: dict[str, str] = {}
    image_number = 0
    image_pattern = re.compile(
        r"\\begin\{center\}\s*\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}\s*\\end\{center\}",
        re.DOTALL,
    )

    def replace_image(match: re.Match[str]) -> str:
        nonlocal image_number
        original = Path(match.group(1)).stem
        token = f"__IMAGE_{image_number}__"
        image_lookup[token] = original
        image_number += 1
        return token

    # Replace figure environments with stable placeholders before block parsing.
    body = image_pattern.sub(replace_image, body)
    # Split the source into non-empty paragraphs/sections for sequential rendering.
    blocks = [block.strip() for block in re.split(r"\n\s*\n", body) if block.strip()]

    # Initialize the Word document and configure page, text, and heading styles.
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.78)
    section.right_margin = Inches(0.78)
    normal = document.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.08
    document.styles["Heading 1"].font.name = "Aptos Display"
    document.styles["Heading 1"].font.size = Pt(15)
    document.styles["Heading 1"].font.bold = True
    document.styles["Title"].font.name = "Aptos Display"
    document.styles["Title"].font.size = Pt(22)

    # Render the title and author/date subtitle centered on the first page.
    title_p = document.add_paragraph(style="Title")
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.add_run(plain_tex(title))
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(16)
    subtitle_run = subtitle.add_run(f"{author}  |  {date}")
    subtitle_run.italic = True
    subtitle_run.font.size = Pt(11)

    captions = {
        "lame": "Figure 1. Euclidean algorithm division steps against log base phi of N.",
        "chash": "Figure 2. Key remapping fractions after adding one server.",
    }

    for block in blocks:
        # Convert each parsed source block to its corresponding Word structure.
        if block.startswith(r"\section*"):
            heading = re.match(r"\\section\*\{([^}]+)\}", block)
            document.add_heading(plain_tex(heading.group(1)), level=1)
        elif block.startswith(r"\begin{itemize}"):
            list_body = block[len(r"\begin{itemize}"):].split(r"\end{itemize}", 1)[0]
            items = re.findall(r"\\item\s+(.*?)(?=\\item|$)", list_body, re.DOTALL)
            for item in items:
                add_rich_paragraph(document, item, style="List Bullet")
        elif block in image_lookup:
            # Insert the generated chart image followed by its explanatory caption.
            key = image_lookup[block]
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
            paragraph.add_run().add_picture(str(figures[key]), width=Inches(6.45))
            caption = document.add_paragraph()
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption.paragraph_format.space_after = Pt(10)
            caption_run = caption.add_run(captions[key])
            caption_run.italic = True
            caption_run.font.size = Pt(9)
        else:
            add_rich_paragraph(document, block)

    for sec in document.sections:
        # Add a page-number field to every section footer.
        set_page_number(sec.footer.paragraphs[0])
    # Store searchable document metadata and write the final DOCX file.
    document.core_properties.title = plain_tex(title)
    document.core_properties.subject = "CNBU101 Lab 01 report"
    document.core_properties.author = plain_tex(author)
    document.save(OUTPUT)
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
