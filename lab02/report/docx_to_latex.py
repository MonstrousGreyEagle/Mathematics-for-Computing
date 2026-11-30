"""Convert a .docx document (including math-heavy lab reports) into a .tex file."""

import argparse
import re
from pathlib import Path

from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

# Single-pass character map for LaTeX escaping and common Unicode symbols
CHAR_MAP = {
    # LaTeX reserved characters
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    # Typography
    "\u2014": "---",
    "\u2013": "--",
    "\u2018": "`",
    "\u2019": "'",
    "\u201c": "``",
    "\u201d": "''",
    "\u00a0": "~",
    # Math operators & relations
    "\u2212": "$-$",  # Unicode minus
    "×": r"$\times$",
    "·": r"$\cdot$",
    "≠": r"$\neq$",
    "≤": r"$\le$",
    "≥": r"$\ge$",
    "≡": r"$\equiv$",
    "≈": r"$\approx$",
    "≃": r"$\simeq$",
    "∈": r"$\in$",
    "∉": r"$\notin$",
    "→": r"$\to$",
    "←": r"$\leftarrow$",
    "↔": r"$\leftrightarrow$",
    "⇒": r"$\Rightarrow$",
    "⇐": r"$\Leftarrow$",
    "∞": r"$\infty$",
    "°": r"$^\circ$",
    "½": r"$\frac{1}{2}$",
    "¼": r"$\frac{1}{4}$",
    "¾": r"$\frac{3}{4}$",
    # Greek & big operators
    "Σ": r"$\sum$",
    "Π": r"$\prod$",
    "Θ": r"$\Theta$",
    "α": r"$\alpha$",
    "β": r"$\beta$",
    "θ": r"$\theta$",
    "π": r"$\pi$",
    "σ": r"$\sigma$",
    "λ": r"$\lambda$",
}

# Fallback regexes for headings stored as Normal paragraphs
SECTION_RE = re.compile(r"^[A-Z]:\s+.+$")
SUBSECTION_RE = re.compile(
    r"^[A-Z](?:\.\d+(?:\([a-z0-9ivx]+\))?(?:,\s*T\d+)?|\s+\([^)]+\)|\s+reflection)\s*:.*$"
)
BULLET_PREFIX_RE = re.compile(r"^\s*[•◦▪●]\s+")


def iter_block_items(doc: Document):
    """Yield Paragraph and Table objects in document order."""
    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, doc)
        elif isinstance(child, CT_Tbl):
            yield Table(child, doc)


def escape_and_convert(text: str) -> str:
    """Escape LaTeX specials and translate Unicode math symbols safely."""
    # Convert simple square roots like √2 or √n before character mapping
    tokens = []
    pos = 0
    for match in re.finditer(r"√([A-Za-z0-9]+)", text):
        tokens.append(_map_chars(text[pos : match.start()]))
        tokens.append(rf"$\sqrt{{{match.group(1)}}}$")
        pos = match.end()
    tokens.append(_map_chars(text[pos:]))
    result = "".join(tokens)

    # Merge adjacent math spans (e.g., $\times$$-$ -> $\times -$)
    result = result.replace("$$", " ")
    return result


def _map_chars(text: str) -> str:
    out = []
    for ch in text:
        if ch == "√":
            out.append(r"$\surd$")
        else:
            out.append(CHAR_MAP.get(ch, ch))
    return "".join(out)


def merge_runs(paragraph: Paragraph):
    """Merge consecutive runs with identical formatting to reduce noisy LaTeX."""
    merged = []
    for run in paragraph.runs:
        if not run.text:
            continue
        style_key = (
            bool(run.bold),
            bool(run.italic),
            bool(run.underline),
            bool(run.font.superscript),
            bool(run.font.subscript),
        )
        if merged and merged[-1][0] == style_key:
            merged[-1] = (style_key, merged[-1][1] + run.text)
        else:
            merged.append((style_key, run.text))
    return merged


def format_paragraph_runs(paragraph: Paragraph, strip_bullet: bool = False) -> str:
    """Convert paragraph runs into formatted LaTeX text."""
    merged = merge_runs(paragraph)
    if not merged:
        text = paragraph.text
        if strip_bullet:
            text = BULLET_PREFIX_RE.sub("", text, count=1)
        return escape_and_convert(text.strip())

    if strip_bullet:
        first_key, first_text = merged[0]
        merged[0] = (first_key, BULLET_PREFIX_RE.sub("", first_text, count=1))

    parts = []
    for (bold, italic, underline, sup, sub), raw_text in merged:
        # Keep leading/trailing whitespace outside formatting macros
        lead = raw_text[: len(raw_text) - len(raw_text.lstrip())]
        trail = raw_text[len(raw_text.rstrip()) :]
        core = raw_text.strip()
        if not core:
            parts.append(raw_text)
            continue

        tex = escape_and_convert(core)
        if sup:
            tex = rf"\textsuperscript{{{tex}}}"
        elif sub:
            tex = rf"\textsubscript{{{tex}}}"
        if underline:
            tex = rf"\underline{{{tex}}}"
        if italic:
            tex = rf"\textit{{{tex}}}"
        if bold:
            tex = rf"\textbf{{{tex}}}"

        parts.append(f"{lead}{tex}{trail}")

    return "".join(parts).strip()


def classify_paragraph(paragraph: Paragraph) -> tuple[str, bool]:
    """Return (kind, strip_bullet) for a paragraph."""
    style_name = (paragraph.style.name or "").lower() if paragraph.style else ""
    plain = paragraph.text.strip()

    if style_name.startswith("heading 1"):
        return ("section", False)
    if style_name.startswith("heading 2"):
        return ("subsection", False)
    if style_name.startswith("heading 3"):
        return ("subsubsection", False)
    if "list bullet" in style_name:
        return ("itemize", bool(BULLET_PREFIX_RE.match(plain)))
    if "list number" in style_name:
        return ("enumerate", False)
    if BULLET_PREFIX_RE.match(plain):
        return ("itemize", True)
    if SECTION_RE.match(plain):
        return ("section", False)
    if SUBSECTION_RE.match(plain):
        return ("subsection", False)

    return ("paragraph", False)


def convert_table(table: Table) -> str:
    """Convert a Word table into a booktabs LaTeX table."""
    if not table.rows:
        return ""

    ncols = max(len(row.cells) for row in table.rows)
    col_spec = "l" * ncols
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        rf"\begin{{tabular}}{{{col_spec}}}",
        r"\toprule",
    ]

    for row_idx, row in enumerate(table.rows):
        cells = []
        for cell in row.cells:
            cell_text = " ".join(
                format_paragraph_runs(p) for p in cell.paragraphs if p.text.strip()
            )
            cells.append(cell_text)
        lines.append(" & ".join(cells) + r" \\")
        if row_idx == 0 and len(table.rows) > 1:
            lines.append(r"\midrule")

    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines)


def build_preamble(title: str, author: str) -> str:
    return rf"""\documentclass[11pt,a4paper]{{article}}

\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[margin=1in]{{geometry}}
\usepackage{{amsmath,amssymb}}
\usepackage{{booktabs}}
\usepackage{{enumitem}}
\usepackage{{graphicx}}
\usepackage{{hyperref}}

\setlist[itemize]{{leftmargin=*, itemsep=2pt}}
\setlist[enumerate]{{leftmargin=*, itemsep=2pt}}

\title{{{escape_and_convert(title)}}}
\author{{{escape_and_convert(author)}}}
\date{{\today}}

\begin{{document}}
\maketitle
"""


def convert_docx_to_tex(
    docx_path: Path, tex_path: Path, title: str, author: str
) -> None:
    doc = Document(docx_path)
    body = []
    open_list = None  # None, "itemize", or "enumerate"

    def close_list():
        nonlocal open_list
        if open_list:
            body.append(rf"\end{{{open_list}}}")
            body.append("")
            open_list = None

    for block in iter_block_items(doc):
        if isinstance(block, Table):
            close_list()
            body.append(convert_table(block))
            body.append("")
            continue

        if not block.text.strip():
            continue

        kind, strip_bullet = classify_paragraph(block)
        content = format_paragraph_runs(block, strip_bullet=strip_bullet)

        if kind in ("itemize", "enumerate"):
            if open_list != kind:
                close_list()
                body.append(rf"\begin{{{kind}}}")
                open_list = kind
            body.append(rf"  \item {content}")
        else:
            close_list()
            if kind == "section":
                body.append(rf"\section{{{content}}}")
            elif kind == "subsection":
                body.append(rf"\subsection{{{content}}}")
            elif kind == "subsubsection":
                body.append(rf"\subsubsection{{{content}}}")
            else:
                body.append(content)
            body.append("")

    close_list()

    full_tex = build_preamble(title, author) + "\n".join(body) + "\n\\end{document}\n"
    tex_path.write_text(full_tex, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Convert a .docx file to a compilable .tex file."
    )
    parser.add_argument("input", type=Path, help="Input .docx file")
    parser.add_argument(
        "-o", "--output", type=Path, help="Output .tex file (default: <input>.tex)"
    )
    parser.add_argument("--title", default="Lab 02 Report", help="Document title")
    parser.add_argument("--author", default="Student Name", help="Document author")
    args = parser.parse_args()

    out_path = args.output or args.input.with_suffix(".tex")
    convert_docx_to_tex(args.input, out_path, args.title, args.author)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
