#!/usr/bin/env python3
"""Python functional verification for FAFFT-style binary polynomial multiplication.

This script mirrors the *verification intent* of `bitpolymul-test.cpp`:
- generate random inputs,
- run a candidate multiplication implementation,
- compare against a trusted reference implementation,
- report pass/fail.

For the HQC-128 example, we use N=17669 and verify multiplication in
R = GF(2)[x] / (x^N - 1), which is the ring used by HQC.
"""

from __future__ import annotations

import argparse
import random
from typing import List


HQC128_N = 17669


def poly_to_int(poly: List[int]) -> int:
    """Pack GF(2) polynomial coefficients into a Python int (bit i = coeff of x^i)."""
    acc = 0
    for i, bit in enumerate(poly):
        if bit & 1:
            acc |= 1 << i
    return acc


def int_to_poly(value: int, length: int) -> List[int]:
    """Unpack Python int bits into GF(2) polynomial coefficients."""
    return [(value >> i) & 1 for i in range(length)]


def clmul_int(a: int, b: int) -> int:
    """Carry-less multiplication over GF(2) using bit operations."""
    out = 0
    while b:
        lsb = b & -b
        shift = lsb.bit_length() - 1
        out ^= a << shift
        b ^= lsb
    return out


def fafft_style_mul(poly_a: List[int], poly_b: List[int]) -> List[int]:
    """Candidate implementation (Python-only functional stand-in for FAFFT path).

    We intentionally ignore ISA/SIMD details and focus only on functional output.
    """
    a = poly_to_int(poly_a)
    b = poly_to_int(poly_b)
    prod = clmul_int(a, b)
    return int_to_poly(prod, len(poly_a) + len(poly_b) - 1)


def reference_mul_naive(poly_a: List[int], poly_b: List[int]) -> List[int]:
    """O(n^2) reference multiplication over GF(2)."""
    out = [0] * (len(poly_a) + len(poly_b) - 1)
    for i, ai in enumerate(poly_a):
        if not ai:
            continue
        for j, bj in enumerate(poly_b):
            if bj:
                out[i + j] ^= 1
    return out


def reduce_mod_xn_minus_1(poly: List[int], n: int) -> List[int]:
    """Reduce polynomial modulo x^n - 1 in GF(2)."""
    out = [0] * n
    for i, c in enumerate(poly):
        if c:
            out[i % n] ^= 1
    return out


def random_sparse_poly(n: int, weight: int, rng: random.Random) -> List[int]:
    """Generate a random binary polynomial with fixed Hamming weight."""
    idx = rng.sample(range(n), weight)
    poly = [0] * n
    for i in idx:
        poly[i] = 1
    return poly


def verify_once(n: int, wa: int, wb: int, rng: random.Random) -> None:
    """Run one full verification case for HQC-like parameters."""
    a = random_sparse_poly(n, wa, rng)
    b = random_sparse_poly(n, wb, rng)

    cand_full = fafft_style_mul(a, b)
    ref_full = reference_mul_naive(a, b)
    if cand_full != ref_full:
        raise AssertionError("Full polynomial multiplication mismatch")

    cand_ring = reduce_mod_xn_minus_1(cand_full, n)
    ref_ring = reduce_mod_xn_minus_1(ref_full, n)
    if cand_ring != ref_ring:
        raise AssertionError("Ring reduction mismatch mod (x^n - 1)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Python FAFFT functional verification with HQC-128 polynomial multiplication example"
    )
    parser.add_argument("--trials", type=int, default=20, help="number of random verification trials")
    parser.add_argument("--seed", type=int, default=2026, help="random seed for reproducibility")
    parser.add_argument("--n", type=int, default=HQC128_N, help="ring degree N (default: HQC-128 N=17669)")
    parser.add_argument("--wa", type=int, default=75, help="Hamming weight for polynomial a")
    parser.add_argument("--wb", type=int, default=75, help="Hamming weight for polynomial b")
    args = parser.parse_args()

    rng = random.Random(args.seed)

    for t in range(args.trials):
        verify_once(args.n, args.wa, args.wb, rng)
        print(f"[OK] trial {t+1}/{args.trials}")

    print("\nAll checks passed.")
    print(f"Verified FAFFT-style functional behavior on HQC-like ring GF(2)[x]/(x^{args.n}-1).")


if __name__ == "__main__":
    main()
