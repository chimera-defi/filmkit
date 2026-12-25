#!/usr/bin/env python3
"""verify_math.py: verify all Frey curve, discriminant, conductor/radical, and Szpiro numbers in Chapter A."""
import math

def factorize(n: int) -> list[int]:
    f = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

def rad(n: int) -> int:
    r = 1
    for p in set(factorize(n)):
        r *= p
    return r

def frey_discriminant(a: int, b: int, c: int) -> int:
    """Discriminant of y^2 = x(x - a)(x + b) with a + b = c is 16 * (a * b * c)^2."""
    assert a + b == c
    e1, e2, e3 = a, 0, -b
    d_roots = 16 * ((e1 - e2) ** 2) * ((e2 - e3) ** 2) * ((e1 - e3) ** 2)
    d_formula = 16 * (a * b * c) ** 2
    assert d_roots == d_formula
    return d_formula

# Example 1: 1 + 8 = 9
a1, b1, c1 = 1, 8, 9
assert math.gcd(a1, b1) == 1 and a1 + b1 == c1
abc1 = a1 * b1 * c1
assert abc1 == 72 and factorize(abc1) == [2, 2, 2, 3, 3]
r1 = rad(abc1)
assert r1 == 6
d1 = frey_discriminant(a1, b1, c1)
assert d1 == 82944

# Example 2: 1 + 4374 = 4375 (classic abc hit)
a2, b2, c2 = 1, 4374, 4375
assert math.gcd(a2, b2) == 1 and a2 + b2 == c2
assert b2 == 2 * (3 ** 7) and c2 == (5 ** 4) * 7
abc2 = a2 * b2 * c2
assert abc2 == 19136250
r2 = rad(abc2)
assert r2 == 210 and r2 == 2 * 3 * 5 * 7
d2 = frey_discriminant(a2, b2, c2)
assert d2 == 5859137025000000
ratio_d2_r2_6 = d2 / (r2 ** 6)
assert round(ratio_d2_r2_6, 1) == 68.3

# Bridge note: |Δ|^(1/6) = 16^(1/6) · (abc)^(1/3) grows like the cube root of abc, not like c, so Szpiro is a close cousin of abc; only the modified Szpiro form matches abc
# Specifically for Fermat A^n + B^n = C^n: Delta = 16 (A*B*C)^(2n), rad(A^n B^n C^n) = rad(A*B*C) <= A*B*C
for A, B, n in [(2, 3, 5), (3, 4, 7)]:
    C_f = A ** n + B ** n
    assert 16 * (A ** n * B ** n * C_f) ** 2 == frey_discriminant(A ** n, B ** n, C_f)

print("verify_math (ch_szpiro): ALL CHECKS PASSED")
print(f"  1+8=9:       abc={abc1}, rad={r1}, Delta={d1:,}")
print(f"  1+4374=4375: abc={abc2:,}, rad={r2}, Delta={d2:,} (~5.86e15), Delta/rad^6={ratio_d2_r2_6:.2f}")
