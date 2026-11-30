"""Interactive menu for the Part H vector-space and toy-NTT exercises."""

from __future__ import annotations

import sys
from pathlib import Path


# Support both ``python experiments/lab_h.py`` and ``python -m experiments.lab_h``.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for path in (ROOT, SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import random

from cnbu_alg.linalg_f import rank_Fp, span_Fp
from cnbu_alg.ntt import intt, negacyclic_schoolbook, ntt


def _rank_real(matrix: list[list[float]], tolerance: float = 1e-9) -> int:
    """Estimate the rank of a small real matrix by elimination."""
    values = [row[:] for row in matrix]
    row_count, column_count = len(values), len(values[0]) if values else 0
    pivot_row = 0
    for column in range(column_count):
        pivot = max(
            range(pivot_row, row_count),
            key=lambda row: abs(values[row][column]),
            default=None,
        )
        if pivot is None or abs(values[pivot][column]) <= tolerance:
            continue
        values[pivot_row], values[pivot] = values[pivot], values[pivot_row]
        scale = values[pivot_row][column]
        values[pivot_row] = [entry / scale for entry in values[pivot_row]]
        for row in range(row_count):
            if row != pivot_row:
                factor = values[row][column]
                values[row] = [
                    entry - factor * pivot_entry
                    for entry, pivot_entry in zip(values[row], values[pivot_row])
                ]
        pivot_row += 1
    return pivot_row


def _loss(weights: list[list[float]], vector: list[float], target: list[float]) -> float:
    """Return half the squared error for the linear map ``weights @ vector``."""
    output = [sum(weight * item for weight, item in zip(row, vector)) for row in weights]
    return 0.5 * sum((value - wanted) ** 2 for value, wanted in zip(output, target))


def extension_rows() -> list[dict[str, object]]:
    """Calculate the H.2/H.3/H.4 rows for the shared extension-check CSV.

    Pre: The finite-field and NTT APIs are importable.
    Post: Returns the span/rank, outer-product, gradient, and NTT check rows.
    Raises: ``ValueError`` if a project API rejects a fixed prime, dimension,
        or vector length.
    Cost: 122 span + 122 finite-field rank + 2 real-rank calls + 6 finite
        differences; 1,001 schoolbook products + 3,000 transforms.
    """
    rows: list[dict[str, object]] = []
    vectors = [(1, 1, 0), (1, 0, 1), (0, 1, 1)]
    for prime, expected_rank, expected_span in ((2, 2, 4), (3, 3, 27)):
        rank = rank_Fp([list(vector) for vector in vectors], prime)
        span_size = len(span_Fp(vectors, prime))
        rows.append({
            "check": f"span_rank_F{prime}",
            "value": f"rank={rank};span={span_size}",
            "expected": f"rank={expected_rank};span={expected_span}",
            "matches": rank == expected_rank and span_size == expected_span,
        })

    rng = random.Random(3)
    random_matches = 0
    for prime in (2, 3, 5):
        for _ in range(40):
            sample = [tuple(rng.randrange(prime) for _ in range(3)) for _ in range(3)]
            random_matches += len(span_Fp(sample, prime)) == prime ** rank_Fp(
                [list(vector) for vector in sample], prime
            )
    rows.append({
        "check": "span_size_equals_p_to_rank_120_samples",
        "value": random_matches,
        "expected": 120,
        "matches": random_matches == 120,
    })

    u, v = [1, 2, 3], [4, 5]
    outer = [[u[i] * v[j] for j in range(2)] for i in range(3)]
    f1, f2 = [1, 0, 0], [0, 1, 0]
    e1, e2 = [1, 0], [0, 1]
    rank_outer = _rank_real(outer)
    rank_sum = _rank_real([
        [e1[i] * f1[j] + e2[i] * f2[j] for j in range(3)] for i in range(2)
    ])
    rows.append({
        "check": "outer_product_ranks",
        "value": f"{rank_outer},{rank_sum}",
        "expected": "1,2",
        "matches": rank_outer == 1 and rank_sum == 2,
    })

    weights = [[0.2, -0.1, 0.4], [0.3, 0.5, -0.2]]
    vector, target = [0.6, -0.4, 0.8], [0.1, 0.2]
    output = [sum(weight * item for weight, item in zip(row, vector)) for row in weights]
    analytical = [[(output[i] - target[i]) * vector[j] for j in range(3)] for i in range(2)]
    epsilon = 1e-6
    errors = []
    for i in range(2):
        for j in range(3):
            plus, minus = [row[:] for row in weights], [row[:] for row in weights]
            plus[i][j] += epsilon
            minus[i][j] -= epsilon
            numeric = (_loss(plus, vector, target) - _loss(minus, vector, target)) / (2 * epsilon)
            errors.append(abs(numeric - analytical[i][j]))
    max_error = max(errors)
    rows.append({
        "check": "gradient_finite_difference_max_abs_error",
        "value": max_error,
        "expected": "<1e-8",
        "matches": max_error < 1e-8,
    })

    checkpoint = negacyclic_schoolbook(
        [0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1],
    )
    expected = [16, 0, 0, 0, 0, 0, 0, 0]
    rows.append({
        "check": "negacyclic_X_times_X7",
        "value": checkpoint,
        "expected": expected,
        "matches": checkpoint == expected,
    })

    ntt_matches = 0
    for _ in range(1000):
        left = [rng.randrange(17) for _ in range(8)]
        right = [rng.randrange(17) for _ in range(8)]
        schoolbook = negacyclic_schoolbook(left, right)
        transformed = intt([a * b % 17 for a, b in zip(ntt(left), ntt(right))])
        ntt_matches += schoolbook == transformed
    rows.append({
        "check": "ntt_matches_schoolbook_1000_pairs",
        "value": ntt_matches,
        "expected": 1000,
        "matches": ntt_matches == 1000,
    })
    return rows


def run_h3_experiment() -> bool:
    """Verify H.3 outer-product ranks and the quadratic-loss gradient.

    Pre: NumPy is installed.
    Post: Prints two ranks and finite-difference error; returns whether checks pass.
    Raises: ``ModuleNotFoundError`` if NumPy is unavailable.
    Cost: 2 rank calls + 6 finite differences on fixed 2×3 arrays = O(1).
    """
    # Numpy is an allowed dependency for Part H and gives the rank oracle
    # used by the handout's numerical experiment.
    import numpy as np

    rng = np.random.default_rng(3)
    u = rng.standard_normal(3)
    v = rng.standard_normal(2)
    rank_uv = int(np.linalg.matrix_rank(np.outer(u, v)))

    e1 = rng.standard_normal(3)
    e2 = rng.standard_normal(3)
    f1 = rng.standard_normal(2)
    f2 = rng.standard_normal(2)
    rank_sum = int(np.linalg.matrix_rank(np.outer(e1, f1) + np.outer(e2, f2)))

    weights = rng.standard_normal((2, 3))
    vector = rng.standard_normal(3)
    target = rng.standard_normal(2)

    def objective(matrix: np.ndarray) -> float:
        residual = matrix @ vector - target
        return 0.5 * float(residual @ residual)

    analytic = np.outer(weights @ vector - target, vector)
    epsilon = 1e-6
    numeric = np.empty_like(weights)
    for row in range(weights.shape[0]):
        for column in range(weights.shape[1]):
            perturbation = np.zeros_like(weights)
            perturbation[row, column] = epsilon
            numeric[row, column] = (
                objective(weights + perturbation) - objective(weights - perturbation)
            ) / (2.0 * epsilon)
    max_error = float(np.max(np.abs(analytic - numeric)))
    passed = rank_uv == 1 and rank_sum == 2 and max_error < 1e-8

    print(f"rank(u vᵀ) = {rank_uv}")
    print(f"rank(e₁ f₁ᵀ + e₂ f₂ᵀ) = {rank_sum}")
    print(f"finite-difference gradient max error = {max_error:.3e}")
    print("H.3: PASS" if passed else "H.3: FAIL")
    return passed


def run_h4_experiment() -> bool:
    """Verify the H.4 basis-product and 1,000 deterministic NTT products.

    Pre: The Part H NTT functions are importable.
    Post: Prints the checkpoint and match count; returns whether all checks pass.
    Raises: ``ValueError`` if the NTT API rejects a fixed 8-element vector.
    Cost: 1 checkpoint + 1,000 × (1 schoolbook + 2 NTT + 1 inverse NTT).
    """
    expected = [16, 0, 0, 0, 0, 0, 0, 0]
    checkpoint = negacyclic_schoolbook(
        [0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1],
    )

    rng = random.Random(3)
    matches = 0
    for _ in range(1000):
        left = [rng.randrange(17) for _ in range(8)]
        right = [rng.randrange(17) for _ in range(8)]
        schoolbook = negacyclic_schoolbook(left, right)
        transformed = intt([(a * b) % 17 for a, b in zip(ntt(left), ntt(right))])
        matches += schoolbook == transformed

    passed = checkpoint == expected and matches == 1000
    print(f"H.4 checkpoint X * X^7 = {checkpoint}")
    print(f"H.4 NTT-vs-schoolbook matches: {matches}/1000")
    print("H.4: PASS" if passed else "H.4: FAIL")
    return passed


VECTORS = [(1, 1, 0), (1, 0, 1), (0, 1, 1)]


def run_h2_checkpoint() -> bool:
    """Print and verify the H.2 span-size/rank checkpoint over F2 and F3.

    Pre: The Part H finite-field linear algebra functions are importable.
    Post: Prints both span sizes and ranks; returns whether they match the PDF.
    Raises: ``ValueError`` if a finite-field API rejects ``p ∈ {2,3}`` or a
        fixed 3-vector input.
    Cost: 2 span + 2 rank calls for dimension 3 = O(1).
    """
    results: list[tuple[int, int, int]] = []
    for p in (2, 3):
        span_size = len(span_Fp(VECTORS, p))
        rank = rank_Fp([list(vector) for vector in VECTORS], p)
        results.append((p, span_size, rank))
    passed = results == [(2, 4, 2), (3, 27, 3)]
    print("H.2 checkpoint")
    for p, span_size, rank in results:
        expected = "span=4, rank=2" if p == 2 else "span=27, rank=3"
        print(f"F{p}: span size={span_size}, rank={rank} (expected {expected})")
    print("PASS" if passed else "FAIL")
    return passed


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part H
Vector spaces, outer products, and a toy negacyclic NTT

1) H.2 span/rank checkpoint
2) H.3 outer-product and gradient experiment
3) H.4 negacyclic multiplication and toy NTT experiment
0) Quit
"""


def main() -> None:
    """Run the Part H menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches H.2, H.3, and H.4 checks.
    Raises: ``EOFError`` if input closes; ``ModuleNotFoundError`` if H.3 is
        selected without NumPy; ``ValueError`` if a Part H API rejects its
        fixed prime, dimension, or vector length.
    Cost: Depends on the selected menu action.
    """
    actions = {
        "1": run_h2_checkpoint,
        "2": run_h3_experiment,
        "3": run_h4_experiment,
    }
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 0 to 3.")
            continue
        action()


if __name__ == "__main__":
    main()
