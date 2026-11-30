"""Shared paths, CSV output, and plotting helpers."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

# Resolve paths from this file so scripts work from any directory.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
DATA = ROOT / "data"
FIGURES = ROOT / "figures"
# Prefer the repository source tree without duplicate entries.
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
# Create standard output directories.
DATA.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)


def write_csv(path: Path, fieldnames: list[str], rows) -> None:
    """Write mapping rows as UTF-8 CSV in ``fieldnames`` order.

    Pre: ``rows`` contains mappings with keys from ``fieldnames``.
    Post: ``path`` contains a header and one row per input mapping.
    Raises: Propagates filesystem and CSV serialization errors.
    Cost: O(R*C) writes for R rows and C columns.
    """
    # Permit nested output paths.
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write header and rows in the requested order.
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _pyplot():
    """Return pyplot using the headless Agg backend."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def save_line_plot(path: Path, title: str, xlabel: str, ylabel: str, x, series) -> None:
    """Save a labelled PDF line plot for named series.

    Pre: ``x`` and each series have matching lengths; Matplotlib is installed.
    Post: A PDF plot is written to ``path``.
    Raises: Propagates plotting and filesystem errors.
    Cost: O(P) plot points for P total series values.
    """
    plt = _pyplot()
    # Consistent landscape canvas.
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for name, y in series:
        ax.plot(x, y, marker=".", linewidth=1.2, markersize=3, label=name)
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    # Support nested paths and force PDF output.
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="pdf")
    # Release plotting resources.
    plt.close(fig)


def save_histogram(path: Path, title: str, xlabel: str, series) -> None:
    """Save a PDF histogram comparing named numeric series.

    Pre: Each item is a label and numeric-value sequence; Matplotlib is installed.
    Post: A histogram PDF is written to ``path``.
    Raises: Propagates plotting and filesystem errors.
    Cost: O(N) to plot N supplied values.
    """
    plt = _pyplot()
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for name, values in series:
        ax.hist(values, bins=15, alpha=0.62, label=name)
    ax.set(title=title, xlabel=xlabel, ylabel="Trials")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    # Match line-plot path handling and PDF output.
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="pdf")
    # Release plotting resources.
    plt.close(fig)
