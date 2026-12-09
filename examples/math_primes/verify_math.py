#!/usr/bin/env python3
"""verify_math.py: verify every prime factorization, radical, coprimality, and ratio shown in Math Short B."""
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

# Beat 1 & Frame 0: Fundamental Theorem of Arithmetic
assert factorize(60) == [2, 2, 3, 5]
assert 2**2 * 3 * 5 == 60
assert factorize(84) == [2, 2, 3, 7]
assert 2**2 * 3 * 7 == 84
assert factorize(100) == [2, 2, 5, 5]
assert 2**2 * 5**2 == 100

# Beat 2: Radical (drop repeats)
assert rad(60) == 30 and rad(60) == 2 * 3 * 5
assert factorize(30) == [2, 3, 5] and rad(30) == 30
assert rad(100) == 10 and 100 // rad(100) == 10

# Beat 3: ABC hook
a1, b1, c1 = 5, 8, 13
assert a1 + b1 == c1 and math.gcd(a1, b1) == 1
assert rad(a1 * b1 * c1) == 130 and rad(a1 * b1 * c1) == 2 * 5 * 13
assert 130 // 13 == 10

a2, b2, c2 = 1, 4374, 4375
assert a2 + b2 == c2 and math.gcd(a2, b2) == 1
assert factorize(4374) == [2, 3, 3, 3, 3, 3, 3, 3] and 2 * 3**7 == 4374
assert factorize(4375) == [5, 5, 5, 5, 7] and 5**4 * 7 == 4375
assert rad(a2 * b2 * c2) == 210 and rad(a2 * b2 * c2) == 2 * 3 * 5 * 7
ratio = c2 / rad(a2 * b2 * c2)
assert round(ratio, 1) == 20.8 and round(ratio) == 21

print("verify_math: ALL CHECKS PASSED")
print(f"  60 = {factorize(60)}, rad(60) = {rad(60)}")
print(f"  84 = {factorize(84)}, rad(84) = {rad(84)}")
print(f"  100 = {factorize(100)}, rad(100) = {rad(100)}")
print(f"  5+8=13: rad = {rad(5*8*13)} ({rad(5*8*13)//13}x larger)")
print(f"  1+4374=4375: rad = {rad(1*4374*4375)}, c/rad = {ratio:.4f} (~21x smaller)")
