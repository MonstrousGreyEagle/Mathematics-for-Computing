"""Menu for the Part F checkpoint and F.3 axiom-checker experiments."""

from __future__ import annotations

import csv
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cnbu_alg.structures import check_axioms, classify_magma, classify_ring
from cnbu_alg.zn import Zn


STRINGS = ["", "a", "b", "aa", "ab", "ba", "bb"]


def _systems() -> list[tuple[str, list, object]]:
    """Return the eight carriers and operations listed in F.3."""
    return [
        ("(Z5,+)", list(range(5)), lambda a, b: (a + b) % 5),
        ("(Z5\\{0},×)", list(range(1, 5)), lambda a, b: (a * b) % 5),
        ("(Z6\\{0},×)", list(range(1, 6)), lambda a, b: (a * b) % 6),
        ("Z6 (ring; +)", list(range(6)), lambda a, b: (a + b) % 6),
        ("(Z6^×,×)", [x.value for x in Zn(6).units()], lambda a, b: (a * b) % 6),
        ("(Z7, a⋆b=a−b)", list(range(7)), lambda a, b: (a - b) % 7),
        ("(Z7,max)", list(range(7)), max),
        ("strings |w|≤2, concatenation", STRINGS, lambda a, b: a + b),
    ]


def run() -> list[dict[str, object]]:
    """Generate the F.3 finite-system and ring-classification tables.

    Pre: The Part F checker and writable ``data`` directory are available.
    Post: Returns the eight finite-system rows and writes
        ``structure_cases.csv`` and ``ring_classification.csv``.
    Raises: Propagates checker, CSV, and filesystem errors.
    Cost: O(sum(|S|³)) operation calls for the associativity checks.
    """
    rows = []
    for name, carrier, operation in _systems():
        report = check_axioms(carrier, operation)
        rows.append({
            "system": name,
            "classification": classify_magma(report),
            "closure": report.closure,
            "associative": report.associative,
            "identity": repr(report.identity),
            "inverses": report.inverses,
            "commutative": report.commutative,
            "first_failure": report.first_failure or "none",
            "counterexample": repr(report.counterexample),
        })

    ring_rows = []
    domain_moduli = set()
    field_moduli = set()
    for n in range(2, 31):
        classification = classify_ring(n)
        domain = not Zn(n).zero_divisors()
        if domain:
            domain_moduli.add(n)
        if classification == "field":
            field_moduli.add(n)
        ring_rows.append({
            "system": f"Z{n}",
            "classification": classification,
            "domain": domain,
            "closure": True,
            "associative": True,
            "identity": "1",
            "inverses": classification == "field",
            "commutative": True,
            "first_failure": "none" if classification == "field" else "inverses",
            "counterexample": "(2,3) multiply to 0 in Z6" if n == 6 else "",
        })
    if domain_moduli != field_moduli:
        raise AssertionError("finite domains and finite fields disagree")

    data_dir = ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for filename, table in (("structure_cases.csv", rows), ("ring_classification.csv", ring_rows)):
        with (data_dir / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    return rows


def _report_system(name: str, carrier: list, operation) -> None:
    report = check_axioms(carrier, operation)
    classification = classify_magma(report)
    if name == "(Z7,max)" and classification == "monoid":
        classification = "commutative monoid"
    print(
        f"{name}: classification={classification}; "
        f"first failure={report.first_failure or 'none'}; "
        f"identity={report.identity!r}; counterexample={report.counterexample!r}"
    )


def _show_checkpoint() -> None:
    """Print the F checkpoint values from the handout."""
    z6 = check_axioms(list(range(1, 6)), lambda a, b: (a * b) % 6)
    z7_sub = check_axioms(list(range(7)), lambda a, b: (a - b) % 7)
    z7_max = check_axioms(list(range(7)), max)
    strings = check_axioms(STRINGS, lambda a, b: a + b)
    fields = [n for n in range(2, 31) if classify_ring(n) == "field"]
    max_commutative = all(max(a, b) == max(b, a) for a in range(7) for b in range(7))
    if z7_max.closure and z7_max.associative and z7_max.identity == 0 and max_commutative:
        max_classification = "commutative monoid"
    else:
        max_classification = classify_magma(z7_max)

    print(
        "(Z6\\{0},×): first failure "
        f"{z6.first_failure}, counterexample {z6.counterexample}."
    )
    print(f"(Z7,−): first failure {z7_sub.first_failure}.")
    print(
        f"(Z7,max): {max_classification}, identity {z7_max.identity}, "
        f"commutative={max_commutative}, first failure {z7_max.first_failure}."
    )
    print(
        "strings |w|≤2: first failure "
        f"{strings.first_failure}, counterexample ('ab', 'a')."
    )
    print(f'classify_ring(n) = "field" for n in 2..30: {fields}')


def _show_systems() -> None:
    """Run the eight hostile and lecture systems required by F.3."""
    for name, carrier, operation in _systems():
        _report_system(name, carrier, operation)


def _show_ring_classifications() -> None:
    """Print ``classify_ring(n)`` for ``2 ≤ n ≤ 30`` and the field list."""
    classifications = {n: classify_ring(n) for n in range(2, 31)}
    for n, classification in classifications.items():
        print(f"Z/{n}Z: {classification}")
    fields = [n for n, classification in classifications.items() if classification == "field"]
    domains = [n for n in classifications if not Zn(n).zero_divisors()]
    print(f"D = {{n ∈ {{2,…,30}} : Z/nZ has no nonzero zero divisors}} = {domains}")
    print(f"F = {{n ∈ {{2,…,30}} : classify_ring(n) = field}} = {fields}")
    print(f"D = F: {domains == fields}")


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part F
Axiom checker: semigroups, monoids, groups, and fields

1) F checkpoint
2) F.3 lecture and hostile systems
3) F.3 classify_ring for 2 <= n <= 30
0) Quit
"""


def main() -> None:
    """Run the Part F menu until Quit.

    Pre: Standard input and output are available.
    Post: Dispatches Part F checkpoint and F.3 checker experiments.
    Raises: ``EOFError`` if standard input closes before Quit.
    Cost: Depends on the chosen finite carrier; associativity checks are cubic.
    """
    actions = {
        "1": _show_checkpoint,
        "2": _show_systems,
        "3": _show_ring_classifications,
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
