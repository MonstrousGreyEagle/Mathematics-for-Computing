"""Enumerate operation traces for all 11-bit exponents."""

# ``python -m experiments.modexp_traces`` resolves the package import from the
# repository root, while direct execution places only ``experiments/`` on
# ``sys.path``.  Support both launch forms; the local helper also configures
# ``src/`` so that ``cnbu_alg`` is importable in either case.
try:
    from experiments._common import DATA, write_csv
except ModuleNotFoundError as exc:
    if exc.name != "experiments":
        raise
    from _common import DATA, write_csv
from cnbu_alg.modexp import OpCounter, modpow_ladder, modpow_lr, recover_exponent


def run() -> dict[str, int]:
    """Generate per-exponent traces and summary CSV data.

    Pre: The project modular-exponentiation implementation and data directory exist.
    Post: Returns trace-count statistics and writes two CSV files.
    Raises: ``ValueError`` if modular-exponentiation inputs violate ``e >= 0`` or ``n >= 1``;
        ``OSError`` if CSV output paths cannot be created or written.
    Cost: 2^10 exponentiations × 11-bit scans = O(2^10·11) steps;
        O(2^10) CSV records.
    """
    rows = []
    lr_traces, ladder_traces = set(), set()
    # Enumerate exactly e ∈ [2^10,2^11) (all 11-bit exponents).
    for exponent in range(1 << 10, 1 << 11):
        lr_ops, ladder_ops = OpCounter(), OpCounter()
        lr_value = modpow_lr(5, exponent, 17, lr_ops)
        ladder_value = modpow_ladder(5, exponent, 17, ladder_ops)
        # Compare residues and collect operation traces.
        lr_trace, ladder_trace = "".join(lr_ops.trace), "".join(ladder_ops.trace)
        rows.append({
            "exponent": exponent,
            "left_to_right_trace": lr_trace,
            "ladder_trace": ladder_trace,
            "left_to_right_result": lr_value,
            "ladder_result": ladder_value,
            # Recover the exponent encoded by the trace.
            "recovered_exponent": recover_exponent(lr_trace),
        })
        lr_traces.add(lr_trace)
        ladder_traces.add(ladder_trace)
    # Write one detailed row per exponent.
    trace_path = DATA / "modexp_traces.csv"
    write_csv(trace_path, list(rows[0]), rows)
    summary = {
        "exponents": len(rows),
        "distinct_left_to_right_traces": len(lr_traces),
        "distinct_ladder_traces": len(ladder_traces),
    }
    # Write counts of exponents and distinct traces.
    summary_path = DATA / "modexp_trace_summary.csv"
    write_csv(summary_path, list(summary), [summary])
    print(f"Trace data written to: {trace_path}")
    print(f"Trace summary written to: {summary_path}")
    return summary


if __name__ == "__main__":
    print(run())
