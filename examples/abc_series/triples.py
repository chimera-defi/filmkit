#!/usr/bin/env python3
"""Count coprime sums a + b = c (a < b) up to N where c > rad(abc). Prints the count and the top triples by quality log c / log rad.
Usage: python3 triples.py [N=30000]   (N=30000 checks 136,785,886 sums in a few minutes)"""
import json, math, sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
spf = list(range(N + 1))
for i in range(2, int(N ** .5) + 1):
    if spf[i] == i:
        for j in range(i * i, N + 1, i):
            if spf[j] == j: spf[j] = i

def rad(n):
    r = 1
    while n > 1:
        p = spf[n]; r *= p
        while n % p == 0: n //= p
    return r

R = [0, 1] + [rad(n) for n in range(2, N + 1)]
hits, total = [], 0
for c in range(3, N + 1):
    for a in range(1, (c + 1) // 2):
        b = c - a
        if math.gcd(a, b) != 1: continue
        total += 1
        r = R[a] * R[b] * R[c]          # a, b, c are pairwise coprime, so rad(abc) = rad(a) rad(b) rad(c)
        if c > r: hits.append((math.log(c) / math.log(r), a, b, c, r))
hits.sort(reverse=True)
print(f"sums checked: {total:,}; with c > rad(abc): {len(hits)}")
for q, a, b, c, r in hits[:10]: print(f"q={q:.4f}  {a} + {b} = {c}  rad={r}")
if len(sys.argv) > 2: json.dump([[a, b, c, r, round(q, 4)] for q, a, b, c, r in hits[:60]], open(sys.argv[2], "w"))
