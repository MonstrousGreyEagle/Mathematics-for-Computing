"""Interactive menu for the Part E CRT and RSA-CRT checkpoints."""

from __future__ import annotations

import csv
import random
import statistics
import sys
import time
from itertools import count
from pathlib import Path


# Allow direct execution without an editable install.
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cnbu_alg.crt import crt_coprime, crt_general, is_ring_iso
from cnbu_alg.errors import InconsistentSystemError
from cnbu_alg.euclid import gcd, inverse
from cnbu_alg.modexp import modpow_lr, modpow_rl


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    """Write timing rows as UTF-8 CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _probable_prime(candidate: int, rng: random.Random, rounds: int = 24) -> bool:
    """Return whether ``candidate`` passes a Miller-Rabin probable-prime test."""
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if candidate < 2:
        return False
    for prime in small_primes:
        if candidate == prime:
            return True
        if candidate % prime == 0:
            return False
    odd_part, powers_of_two = candidate - 1, 0
    while odd_part % 2 == 0:
        odd_part //= 2
        powers_of_two += 1
    for _ in range(rounds):
        base = rng.randrange(2, candidate - 1)
        value = modpow_rl(base, odd_part, candidate)
        if value in (1, candidate - 1):
            continue
        for _ in range(powers_of_two - 1):
            value = (value * value) % candidate
            if value == candidate - 1:
                break
        else:
            return False
    return True


def _random_prime(bits: int, rng: random.Random) -> int:
    """Generate an odd probable prime with exactly ``bits`` bits."""
    while True:
        candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if _probable_prime(candidate, rng):
            return candidate


def _median_seconds(function, repetitions: int = 5) -> float:
    """Return the median wall-clock duration of repeated calls."""
    measurements = []
    for _ in range(repetitions):
        start = time.perf_counter()
        function()
        measurements.append(time.perf_counter() - start)
    return statistics.median(measurements)


def run_rsa_timing() -> list[dict[str, object]]:
    """Compare direct RSA decryption with RSA-CRT on ten seeded key samples.

    Pre: The source arithmetic APIs and writable ``data`` directory are
        available.
    Post: Returns one toy row and ten 1024-bit timing rows; writes
        ``data/rsa_crt_timing.csv``.
    Raises: ``OSError`` if ``data`` cannot be created or the CSV cannot be
        written; ``ValueError`` if CRT rejects a generated modulus pair as
        non-coprime; ``NotInvertibleError`` if the gcd check and inverse API
        disagree about coprimality.
    Cost: 10 accepted 512-bit probable-prime pairs (Miller–Rabin/rejection
        retries); per pair, 1 encryption + 1 key inverse + 2 correctness
        decryptions + 5 direct + 5 CRT timed calls (including recombination);
        plus toy case, gcd checks, and CSV output.
    """
    toy_p, toy_q, toy_d, toy_c = 5, 11, 27, 8
    toy_mp = modpow_rl(toy_c, toy_d % (toy_p - 1), toy_p)
    toy_mq = modpow_rl(toy_c, toy_d % (toy_q - 1), toy_q)
    toy_message = crt_coprime([toy_mp, toy_mq], [toy_p, toy_q])

    rows = [
        {
            "case": "toy",
            "trial": "",
            "seed": "",
            "bits": 6,
            "direct_seconds": "",
            "crt_seconds": "",
            "speedup": "",
            "message": toy_message,
            "matches": toy_message == 2,
        },
    ]

    # Derive ten distinct, reproducible seeds; each trial gets an independent RNG.
    trial_seeds = random.Random(3).sample(range(1 << 32), 10)
    for trial, seed in enumerate(trial_seeds, start=1):
        rng = random.Random(seed)
        while True:
            p, q = _random_prime(512, rng), _random_prime(512, rng)
            if p == q:
                continue
            modulus = p * q
            if modulus.bit_length() == 1024:
                break
        totient = (p - 1) * (q - 1)
        public_exponent = 65537
        while gcd(public_exponent, totient) != 1:
            public_exponent += 2
        private_exponent = inverse(public_exponent, totient)
        message = rng.randrange(2, modulus)
        ciphertext = modpow_lr(message, public_exponent, modulus)

        def direct_decrypt() -> int:
            return modpow_lr(ciphertext, private_exponent, modulus)

        def crt_decrypt() -> int:
            message_p = modpow_lr(ciphertext % p, private_exponent % (p - 1), p)
            message_q = modpow_lr(ciphertext % q, private_exponent % (q - 1), q)
            return crt_coprime([message_p, message_q], [p, q])

        direct = direct_decrypt()
        crt = crt_decrypt()
        direct_time = _median_seconds(direct_decrypt)
        crt_time = _median_seconds(crt_decrypt)
        rows.append({
            "case": "1024-bit modulus",
            "trial": trial,
            "seed": seed,
            "bits": modulus.bit_length(),
            "direct_seconds": direct_time,
            "crt_seconds": crt_time,
            "speedup": direct_time / crt_time,
            "message": message,
            "matches": direct == crt == message,
        })

    _write_csv(
        ROOT / "data" / "rsa_crt_timing.csv",
        list(rows[0]),
        rows,
    )
    return rows


MENU = """CNBU101 Mathematics for Computing - Lab 01 Part E
Chinese Remainder Theorem and RSA-CRT

1) E.2 checkpoint
2) E.3 checkpoint
3) E.3(a) additive-order invariant
4) E.3(b) toy RSA-CRT derivation
5) E.3(c) RSA versus RSA-CRT timing
0) Quit
"""


def _print_e2_checkpoint() -> None:
    """Print every E.2 checkpoint value."""
    print(f"crt_coprime([1,2,3],[4,5,7]) = {crt_coprime([1, 2, 3], [4, 5, 7])}")
    print(f"crt_general([3,5],[4,6]) = {crt_general([3, 5], [4, 6])}")
    try:
        crt_general([1, 2], [4, 6])
    except InconsistentSystemError:
        print("crt_general([1,2],[4,6]) raises InconsistentSystemError")
    else:
        raise RuntimeError("inconsistent CRT checkpoint did not raise")
    print(f"is_ring_iso(6,[2,3]) = {is_ring_iso(6, [2, 3])}")
    print(f"is_ring_iso(4,[2,2]) = {is_ring_iso(4, [2, 2])}")


def _additive_order(element, add, identity) -> int:
    """Return the least positive k with k*element equal to identity."""
    current = identity
    for order in count(1):
        current = add(current, element)
        if current == identity:
            return order


def _orders_z4() -> list[tuple[int, int]]:
    """Return additive orders for every element of Z_4."""
    add = lambda a, b: (a + b) % 4
    return [(element, _additive_order(element, add, 0)) for element in range(4)]


def _orders_z2x_z2() -> list[tuple[tuple[int, int], int]]:
    """Return additive orders for every element of Z_2 x Z_2."""
    add = lambda a, b: ((a[0] + b[0]) % 2, (a[1] + b[1]) % 2)
    elements = [(a, b) for a in range(2) for b in range(2)]
    return [(element, _additive_order(element, add, (0, 0))) for element in elements]


def _print_e3a() -> None:
    """Print additive orders and the resulting non-isomorphism invariant."""
    orders_z4 = _orders_z4()
    orders_product = _orders_z2x_z2()
    print("E.3(a) additive orders")
    print(f"Z4: {orders_z4}")
    print(f"Z2 x Z2: {orders_product}")
    print("Therefore the groups are not isomorphic: isomorphisms preserve element orders.")


def _toy_rsa_values() -> dict[str, int]:
    """Compute the handout's toy RSA-CRT values."""
    p, q, d, ciphertext = 5, 11, 27, 8
    dp, dq = d % (p - 1), d % (q - 1)
    message_p = modpow_rl(ciphertext, dp, p)
    message_q = modpow_rl(ciphertext, dq, q)
    reconstructed = crt_coprime([message_p, message_q], [p, q])
    direct = modpow_rl(ciphertext, d, p * q)
    return {
        "p": p,
        "q": q,
        "d": d,
        "ciphertext": ciphertext,
        "dp": dp,
        "dq": dq,
        "message_p": message_p,
        "message_q": message_q,
        "reconstructed": reconstructed,
        "direct": direct,
    }


def _print_e3_checkpoint() -> None:
    """Print the E.3 toy RSA-CRT checkpoint."""
    values = _toy_rsa_values()
    print("E.3 checkpoint: toy RSA-CRT")
    print(f"m_p = {values['message_p']}; m_q = {values['message_q']}; m = {values['reconstructed']}")
    print(f"Direct decryption = {values['direct']}; matches direct = {values['reconstructed'] == values['direct']}")


def _print_e3b() -> None:
    """Print the toy RSA derivation and a case where exponent reduction fails."""
    values = _toy_rsa_values()
    print("E.3(b) toy RSA-CRT derivation")
    print(f"p={values['p']}, q={values['q']}, d={values['d']}, c={values['ciphertext']}, N={values['p'] * values['q']}")
    print(f"d mod (p-1) = {values['dp']}; d mod (q-1) = {values['dq']}")
    print(f"m_p = 8^{values['dp']} mod 5 = {values['message_p']}")
    print(f"m_q = 8^{values['dq']} mod 11 = {values['message_q']}")
    print(f"CRT reconstruction m = {values['reconstructed']}")
    print(f"Direct 8^27 mod 55 = {values['direct']}; matches = {values['reconstructed'] == values['direct']}")

    # Fermat exponent reduction requires the base to be a unit modulo the prime.
    invalid_direct = modpow_rl(5, 4, 5)
    invalid_reduced = modpow_rl(5, 4 % (5 - 1), 5)
    print("Reduction is invalid when the base is divisible by the prime:")
    print(f"5^4 mod 5 = {invalid_direct}, but 5^(4 mod 4) mod 5 = {invalid_reduced}")


def _print_e3c() -> None:
    """Run and summarize ten seeded 1024-bit RSA versus RSA-CRT trials."""
    rows = run_rsa_timing()
    benchmarks = [row for row in rows if row["case"] == "1024-bit modulus"]
    csv_path = (ROOT / "data" / "rsa_crt_timing.csv").resolve()
    print("E.3(c) RSA versus RSA-CRT timing (10 seeded random key samples)")
    for benchmark in benchmarks:
        print(
            f"Trial {benchmark['trial']:>2}, seed={benchmark['seed']}: "
            f"{benchmark['bits']}-bit modulus; "
            f"direct={float(benchmark['direct_seconds']):.6f}s; "
            f"CRT={float(benchmark['crt_seconds']):.6f}s; "
            f"speed-up={float(benchmark['speedup']):.2f}x; "
            f"matches={benchmark['matches']}"
        )
    median_direct = statistics.median(float(row["direct_seconds"]) for row in benchmarks)
    median_crt = statistics.median(float(row["crt_seconds"]) for row in benchmarks)
    median_speedup = statistics.median(float(row["speedup"]) for row in benchmarks)
    print(f"Median direct time: {median_direct:.6f}s")
    print(f"Median CRT time: {median_crt:.6f}s")
    print(f"Median measured speed-up: {median_speedup:.2f}x")
    print(f"All decryptions match: {all(bool(row['matches']) for row in benchmarks)}")
    print("Expected speed-up: about 4x under schoolbook multiplication, because two 512-bit exponentiations cost about one quarter of a 1024-bit exponentiation; the measured Python value is machine-dependent.")
    print(f"CSV written to: {csv_path}")


def main() -> None:
    """Run the Part E menu until the user selects Quit.

    Pre: Standard input and output are available.
    Post: Dispatches selected CRT and RSA-CRT tasks; reports the expected
        E.2 ``InconsistentSystemError`` checkpoint without propagating it.
    Raises: ``EOFError`` if input closes; ``RuntimeError`` if a checkpoint
        invariant fails; propagates ``OSError``, ``ValueError`` (except the
        caught E.2 inconsistency), or ``NotInvertibleError`` from a selected
        task's output or arithmetic operation.
    Cost: Depends on the selected menu actions; RSA timing includes key generation.
    """
    while True:
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        if choice == "1":
            _print_e2_checkpoint()
        elif choice == "2":
            _print_e3_checkpoint()
        elif choice == "3":
            _print_e3a()
        elif choice == "4":
            _print_e3b()
        elif choice == "5":
            _print_e3c()
        else:
            print("Choose a number from 0 to 5.")


if __name__ == "__main__":
    main()
