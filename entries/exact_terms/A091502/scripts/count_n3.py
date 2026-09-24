#!/usr/bin/env python3
"""Stdlib exact count of real-diagonalizable n by n ternary matrices, n<=3."""

from __future__ import annotations

from fractions import Fraction
from itertools import product


def trim(poly: list[Fraction]) -> list[Fraction]:
    poly = list(poly)
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def add(left: list[Fraction], right: list[Fraction]) -> list[Fraction]:
    n = max(len(left), len(right))
    return trim(
        [(left[i] if i < len(left) else Fraction(0)) + (right[i] if i < len(right) else Fraction(0))
         for i in range(n)]
    )


def mul(left: list[Fraction], right: list[Fraction]) -> list[Fraction]:
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return trim(result)


def scale(poly: list[Fraction], coeff: Fraction) -> list[Fraction]:
    return trim([coeff * term for term in poly])


def det_poly(matrix: list[list[list[Fraction]]]) -> list[Fraction]:
    n = len(matrix)
    if n == 1:
        return matrix[0][0]
    total: list[Fraction] = [Fraction(0)]
    for col in range(n):
        minor = [
            [matrix[i][j] for j in range(n) if j != col]
            for i in range(1, n)
        ]
        sign = Fraction(1 if col % 2 == 0 else -1)
        total = add(total, scale(mul(matrix[0][col], det_poly(minor)), sign))
    return total


def characteristic(entries: tuple[int, ...], n: int) -> list[Fraction]:
    matrix = []
    for i in range(n):
        row = []
        for j in range(n):
            poly = [Fraction(-entries[i * n + j]), Fraction(0)]
            if i == j:
                poly = add(poly, [Fraction(0), Fraction(1)])
            row.append(poly)
        matrix.append(row)
    return det_poly(matrix)


def divmod_poly(a: list[Fraction], b: list[Fraction]) -> tuple[list[Fraction], list[Fraction]]:
    a, b = trim(a), trim(b)
    if b == [Fraction(0)]:
        raise ZeroDivisionError
    q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
    while a != [Fraction(0)] and len(a) >= len(b):
        k = len(a) - len(b)
        t = a[-1] / b[-1]
        q[k] += t
        for j, value in enumerate(b):
            a[j + k] -= t * value
        a = trim(a)
    return trim(q), a


def derivative(poly: list[Fraction]) -> list[Fraction]:
    return trim([i * poly[i] for i in range(1, len(poly))] or [Fraction(0)])


def squarefree_part(poly: list[Fraction]) -> list[Fraction]:
    a, b = poly, derivative(poly)
    while b != [Fraction(0)]:
        a, b = b, divmod_poly(a, b)[1]
    gcd = [term / a[-1] for term in a]
    q, remainder = divmod_poly(poly, gcd)
    if remainder != [Fraction(0)]:
        raise ArithmeticError("gcd did not divide")
    return q


def variations(signs: list[int]) -> int:
    return sum(a != b for a, b in zip(signs, signs[1:]))


def real_root_count(q: list[Fraction]) -> int:
    sturm = [q, derivative(q)]
    while sturm[-1] != [Fraction(0)]:
        remainder = divmod_poly(sturm[-2], sturm[-1])[1]
        if remainder == [Fraction(0)]:
            break
        remainder = [-term / abs(remainder[-1]) for term in remainder]
        sturm.append(remainder)
    plus = [1 if poly[-1] > 0 else -1 for poly in sturm]
    minus = [sign * ((-1) ** (len(poly) - 1)) for poly, sign in zip(sturm, plus)]
    return variations(minus) - variations(plus)


def mat_mul(left: list[list[int]], right: list[list[int]], n: int) -> list[list[int]]:
    result = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            result[i][j] = sum(left[i][k] * right[k][j] for k in range(n))
    return result


def eval_poly(q: list[Fraction], entries: tuple[int, ...], n: int) -> bool:
    # q is low-degree first, integer coefficients.
    coeffs = [int(term) for term in q]
    matrix = [[entries[i * n + j] for j in range(n)] for i in range(n)]
    acc = [[0] * n for _ in range(n)]
    identity = [[int(i == j) for j in range(n)] for i in range(n)]
    for coeff in reversed(coeffs):
        acc = mat_mul(acc, matrix, n)
        for i in range(n):
            acc[i][i] += coeff
    return all(acc[i][j] == 0 for i in range(n) for j in range(n))


def real_diagonalizable(entries: tuple[int, ...], n: int) -> bool:
    p = characteristic(entries, n)
    q = squarefree_part(p)
    if real_root_count(q) != len(q) - 1:
        return False
    if len(q) == n + 1:
        return True
    return eval_poly(q, entries, n)


def count(n: int) -> int:
    if n < 1 or n > 3:
        raise ValueError("this stdlib checker supports n=1,2,3")
    total = 0
    for entries in product((-1, 0, 1), repeat=n * n):
        if real_diagonalizable(entries, n):
            total += 1
    return total


def main() -> None:
    expected = {1: 3, 2: 51, 3: 6225}
    obtained = {}
    for n, value in expected.items():
        got = count(n)
        obtained[n] = got
        if got != value:
            raise AssertionError(f"n={n}: expected {value}, got {got}")
        print(f"A091502({n}) = {got}", flush=True)
    print("stdlib n=1..3 match the published prefix 3,51,6225")
    return obtained


if __name__ == "__main__":
    main()
