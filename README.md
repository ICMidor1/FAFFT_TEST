# Multiplication for Long binary Polynomials.

1. Type make for building bitpolymul-test

2. run run_test.sh for benchmarking polynomial multiplications.


BitPolyMul is the implementation of the APPENDIX of http://arxiv.org/abs/1708.09746 .

## Python functional verification (HQC-128 example)

A Python verification script is provided to check FAFFT-style binary polynomial multiplication
functionality without any SIMD/ISA dependency:

```bash
python3 python_fafft_verify_hqc128.py --trials 20
```

It uses the HQC-128 ring size example `N=17669` and verifies:
1. full GF(2) polynomial multiplication result consistency,
2. reduction consistency in `GF(2)[x]/(x^N-1)`.
