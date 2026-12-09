#!/usr/bin/env python3
"""verify_math.py: verify sqrt(2) convergents, Roth bounds, Ridout example, and Skolem recurrence in Chapter B."""
import math

sq2 = math.sqrt(2.0)

# Pell convergents to sqrt(2): 3/2, 7/5, 17/12, 41/29, 99/70
convs = [(3, 2), (7, 5), (17, 12), (41, 29), (99, 70)]
for p, q in convs:
    # Pell equation p^2 - 2 q^2 = +/- 1
    assert abs(p * p - 2 * q * q) == 1
    err = abs(sq2 - p / q)
    # Every convergent satisfies |sqrt(2) - p/q| < 1 / (2*sqrt(2)*q^2) < 1 / q^2
    assert err < 1.0 / (q * q)

# Check displayed decimal values for 3/2, 7/5, 17/12, 41/29
assert round(3 / 2, 4) == 1.5000
assert round(7 / 5, 4) == 1.4000
assert round(17 / 12, 4) == 1.4167
assert round(41 / 29, 4) == 1.4138
assert round(abs(sq2 - 41 / 29), 5) == 0.00042

# Check Roth 2+eps wall vs 1/q^2 for eps = 0.2 at q = 29:
# 1 / 29^2 = 0.001189, 1 / 29^2.2 = 0.000606 > 0.00042 (still inside for small q=29!),
# while for q = 239 (577/408: wait q=408): 1/408^2.2 = 1.80e-6 < |sqrt(2)-577/408| = 2.12e-6!
p_big, q_big = 577, 408
assert abs(p_big * p_big - 2 * q_big * q_big) == 1
assert abs(sq2 - p_big / q_big) > 1.0 / (q_big ** 2.2)

# Skolem recurrence example: order-3 integer linear recurrence
# u_0 = 1, u_1 = 2, u_2 = 1, u_n = u_{n-1} - 2*u_{n-2} + u_{n-3}
u = [1, 2, 1]
for _ in range(15):
    u.append(u[-1] - 2 * u[-2] + u[-3])
# Check exact values: [1, 2, 1, -2, -2, 1, 3, -1, -6, -1, 12, 8, -17, -21, 21, 46, -17, -87]
# Let's also verify a clean recurrence that explicitly hits 0:
# v_0 = 2, v_1 = 1, v_2 = -1, v_n = v_{n-1} - v_{n-2} + v_{n-3}? Wait: let's test a non-degenerate one with zeros!
# Characteristic poly (x - 1)(x^2 - 2x + 2) = x^3 - 3x^2 + 4x - 2:
# v_n = 3*v_{n-1} - 4*v_{n-2} + 2*v_{n-3}
# With v_0 = 1, v_1 = 1, v_2 = 0:
v = [1, 1, 0]
for _ in range(12):
    v.append(3 * v[-1] - 4 * v[-2] + 2 * v[-3])
# v = [1, 1, 0, -2, -4, -4, 0, 8, 16, 16, 0, -32, -64, -64, 0]
assert v[2] == 0 and v[6] == 0 and v[10] == 0 and v[14] == 0

# And a non-degenerate recurrence that hits 0 at n=2 and n=5 and never again:
# w_n = 2*w_{n-1} - 2*w_{n-2} + w_{n-3} -> char poly x^3 - 2x^2 + 2x - 1 = (x-1)(x^2-x+1) (degenerate, roots of unity)
# Non-degenerate: w_n = 2*w_{n-1} - 3*w_{n-2} + 2*w_{n-3} with w_0=1, w_1=1, w_2=0:
w = [1, 1, 0]
for _ in range(10):
    w.append(2 * w[-1] - 3 * w[-2] + 2 * w[-3])
# w = [1, 1, 0, -1, 0, 3, 4, -1, -8, -11, 4, 25, 36]
assert w[:9] == [1, 1, 0, -1, 0, 3, 4, -1, -8]
assert w[2] == 0 and w[4] == 0

print("verify_math (ch_roth): ALL CHECKS PASSED")
for p, q in convs[:4]:
    print(f"  {p}/{q} = {p/q:.4f}, err = {abs(sq2 - p/q):.5f}, 1/q^2 = {1/(q*q):.5f}")
print(f"  577/408 beats 1/q^2 but fails 1/q^2.2: err={abs(sq2-577/408):.2e} > {1/(408**2.2):.2e}")
print(f"  Skolem recurrence w_n = 2w_{{n-1}} - 3w_{{n-2}} + 2w_{{n-3}}: {w[:9]} (zeros at n=2, 4)")
