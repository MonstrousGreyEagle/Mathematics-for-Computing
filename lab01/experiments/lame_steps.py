"""Run the Part B.3 Lamé experiment and write its CSV/PDF outputs."""

from __future__ import annotations

import csv
import math
import random
import sys
from pathlib import Path


# Add the sibling source tree for standalone execution.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cnbu_alg.euclid import steps


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, float | int]]) -> None:
    """Write mapping rows as UTF-8 CSV in ``fieldnames`` order."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _save_line_plot(path: Path, x: list[float], worst: list[int], average: list[float]) -> None:
    """Save worst-case and average step curves as a PDF."""
    import matplotlib

    # Use a headless backend.
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    figure, axes = plt.subplots(figsize=(7.2, 4.4))
    # Exact Fibonacci worst case.
    axes.plot(
        x,
        worst,
        marker=".",
        linewidth=1.2,
        markersize=3,
        label="Worst case (Fibonacci pairs)",
    )
    # Sampled mean.
    axes.plot(
        x,
        average,
        marker=".",
        linewidth=1.2,
        markersize=3,
        label="Random-pair average",
    )
    axes.set(title="Euclidean algorithm steps", xlabel="log_phi(N)", ylabel="Division steps")
    axes.grid(True, alpha=0.25)
    axes.legend()
    figure.tight_layout()
    figure.savefig(path, format="pdf")
    plt.close(figure)


def fib_worst_pair(limit: int) -> tuple[int, int, int]:
    """Return the consecutive-Fibonacci witness with maximal steps ≤ ``limit``.

    Pre: ``limit >= 1``.
    Post: Returns ``(a,b,steps(a,b))`` for a maximizing Fibonacci pair.
    Raises: ``ValueError`` if ``limit < 1``.
    Cost: O(log limit) Fibonacci pairs, each measured by Euclid's algorithm.
    """
    if limit < 1:
        raise ValueError("limit must be at least 1")

    # Start with (F_2, F_1) = (1, 1), then advance by Fibonacci recurrence.
    a, b = 1, 1
    best_a, best_b, maximum = a, b, steps(a, b)
    while a <= limit:
        # Count the divisions for this consecutive Fibonacci pair.
        count = steps(a, b)
        if count > maximum:
            # Keep the witness whenever it improves the best count seen so far.
            best_a, best_b, maximum = a, b, count
        # Shift (F_(j+1), F_j) to the next pair (F_(j+2), F_(j+1)).
        a, b = a + b, a
    return best_a, best_b, maximum


def _fib_max_steps(limit: int) -> int:
    """Return the maximal Fibonacci-pair step count up to ``limit``."""
    return fib_worst_pair(limit)[2]


def _sample_average_steps(limit: int, sample_count: int, rng: random.Random) -> float:
    """Estimate mean steps over ``sample_count`` uniform ordered pairs."""
    if limit < 1 or sample_count < 1:
        raise ValueError("limit and sample_count must be positive")

    total = 0
    for _ in range(sample_count):
        # The lab samples ordered pairs; a and b need not satisfy a >= b.
        a = rng.randint(1, limit)
        b = rng.randint(1, limit)
        total += steps(a, b)
    return total / sample_count


def run(max_limit: int = 2000, sample_count: int = 5000) -> list[dict[str, float | int]]:
    """Generate Lamé worst-case/average rows and the PDF plot.

    Pre: ``max_limit >= 10`` is divisible by 10; ``sample_count >= 1``.
    Post: Returns measurement rows and writes ``data/lame.csv`` and ``figures/lame.pdf``.
    Raises: ``ValueError`` for invalid parameters; propagates plotting/I/O errors.
    Cost: O((max_limit/10)*sample_count*log(max_limit)) plus plot output.
    """
    if max_limit < 10 or sample_count < 1 or max_limit % 10:
        raise ValueError(
            "max_limit must be a positive multiple of 10 and "
            "sample_count must be positive"
        )

    # Fixed seed 3 makes the B.3 random experiment reproducible.
    rng = random.Random(3)
    # Golden ratio: phi = (1 + sqrt(5)) / 2.
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    rows: list[dict[str, float | int]] = []
    for limit in range(10, max_limit + 1, 10):
        # B.1(c): Fibonacci inputs attain the exact worst count up to this N.
        worst_a, worst_b, worst = fib_worst_pair(limit)
        # Estimate the average over sample_count ordered, uniform draws from
        # [1, N]^2; the seeded generator makes these draws repeatable.
        average = _sample_average_steps(limit, sample_count, rng)
        # log_phi(N) = log(N) / log(phi), the x-axis requested in B.3.
        log_phi_n = math.log(limit, phi)
        rows.append({
            "N": limit,
            "log_phi_N": log_phi_n,
            "worst_a": worst_a,
            "worst_b": worst_b,
            "worst_steps": worst,
            # The generic name remains correct when sample_count is customized.
            "average_steps": average,
        })

    # Derive the CSV header from the row keys, preserving the same column
    # order and names in the returned dictionaries and the saved table.
    csv_path = ROOT / "data" / "lame.csv"
    pdf_path = ROOT / "figures" / "lame.pdf"
    # Persist the tabular measurements as the lab's CSV deliverable.
    _write_csv(csv_path, list(rows[0]), rows)
    # Plot both measured series against log_phi(N) and save the PDF figure.
    _save_line_plot(
        pdf_path,
        [float(row["log_phi_N"]) for row in rows],
        [int(row["worst_steps"]) for row in rows],
        [float(row["average_steps"]) for row in rows],
    )
    # This message is useful both for a direct script run and for an auditor
    # watching the interactive menu call this function.
    print(f"Task B.3 complete: generated {len(rows)} rows.")
    print(f"  CSV: {csv_path}")
    print(f"  PDF: {pdf_path}")
    return rows


if __name__ == "__main__":
    # A direct execution runs the complete reproducible B.3 experiment.
    run()
