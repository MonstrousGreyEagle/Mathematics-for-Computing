"""Run every selected Lab 01 experiment and regenerate its data and figures."""

from __future__ import annotations

from experiments._common import DATA, FIGURES, write_csv
from experiments import lab_a, lab_b, lab_c, lab_d, lab_e, lab_f, lab_g, lab_h, lab_i
from experiments.lame_steps import run as run_lame
from experiments.modexp_traces import run as run_modexp_traces
from experiments.phi_table import run as run_phi_table


def run_all() -> list[str]:
    """Run all required experiments for Parts A–J and return generated files.

    Pre: Project dependencies for experiments, including NumPy/Matplotlib, are installed.
    Post: Regenerates every selected experiment CSV and figure in ``data/`` and
        ``figures/``; returns their workspace-relative paths.
    Raises: ``OSError`` for output failures; propagates experiment API,
        arithmetic, and optional-dependency exceptions.
    Cost: Includes 10 RSA probable-prime trials, 5,000 Lamé samples per N,
        2,000 modular-power checks, and 1,000 NTT product checks.
    """
    print("[A] Residues, well-definedness, and unit/zero-divisor checks")
    lab_a.run()

    print("[B] Euclid checkpoints, random checks, and Lamé experiment")
    lab_b._print_checkpoint()
    lab_b._run_random_tests()
    run_lame()

    print("[C] Linear-congruence checkpoints, counts, and random checks")
    lab_c._show_checkpoint()
    lab_c._show_random_test()

    print("[D] Modular-exponentiation checkpoints, property checks, and traces")
    lab_d._print_checkpoint()
    lab_d._run_random_tests()
    run_modexp_traces()

    print("[E] CRT/RSA-CRT checkpoints and timing experiment")
    lab_e._print_e2_checkpoint()
    lab_e._print_e3a()
    lab_e._print_e3b()
    lab_e._print_e3c()

    print("[F] Finite-carrier and finite-domain/field experiments")
    lab_f._show_checkpoint()
    lab_f.run()

    print("[G–H] Polynomial, AES, vector-space, gradient, and NTT experiments")
    lab_g.run_g2_checkpoint()
    lab_g.run_g3_experiment()
    extension_rows = lab_g.extension_rows() + lab_h.extension_rows()
    write_csv(DATA / "extension_checks.csv", list(extension_rows[0]), extension_rows)
    lab_h.run_h2_checkpoint()
    lab_h.run_h3_experiment()
    lab_h.run_h4_experiment()

    print("[I] Selected applications: overflow (I.1) and serial arithmetic (I.2)")
    lab_i.run_i1_experiment()
    lab_i._run_i2()

    print("[J] Totient and cyclic-unit-group table")
    run_phi_table()

    expected = sorted(
        [str(path.relative_to(DATA.parent)) for path in DATA.glob("*.csv")]
        + [str(path.relative_to(DATA.parent)) for path in FIGURES.glob("*.pdf")]
    )
    required = {
        "data/extension_checks.csv", "data/lab_b_random.csv", "data/lab_c_random.csv",
        "data/lab_d_random.csv", "data/lame.csv", "data/modexp_trace_summary.csv",
        "data/modexp_traces.csv", "data/overflow_case.csv", "data/phi_table.csv",
        "data/ring_classification.csv", "data/rsa_crt_timing.csv",
        "data/structure_cases.csv", "data/well_definedness.csv", "figures/lame.pdf",
    }
    missing = required.difference(expected)
    if missing:
        raise FileNotFoundError(f"Expected experiment outputs were not generated: {sorted(missing)}")
    print(f"All experiments complete; verified {len(expected)} data/figure files.")
    return expected


def main() -> None:
    """Run all experiments and list their generated artifacts.

    Pre: Required experiment dependencies are installed.
    Post: Prints each generated CSV/figure path.
    Raises: Propagates failures from ``run_all``.
    Cost: Same as ``run_all``.
    """
    for path in run_all():
        print(path)


if __name__ == "__main__":
    main()
