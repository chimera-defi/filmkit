#!/usr/bin/env python3
"""Checks every number the shadows film states. Exit 1 on any failure."""
from math import isqrt
import itertools
def isprime(n): return n>1 and all(n%d for d in range(2,isqrt(n)+1))
ok=True
def chk(name,c):
    global ok; print(('PASS ' if c else 'FAIL ')+name); ok&=bool(c)
P=[p for p in range(2,200) if isprime(p)]
two=lambda p:any(isqrt(p-x*x)**2==p-x*x for x in range(1,isqrt(p)+1))
chk('p odd prime is a sum of two squares iff p%4==1 (p<200)',all(two(p)==(p%4==1) for p in P if p>2))
chk('5=1+4, 13=4+9, 17=1+16, 29=4+25',all(a*a+b*b==n for n,a,b in((5,1,2),(13,2,3),(17,1,4),(29,2,5))))
chk('5=(2+i)(2-i) 13=(3+2i)(3-2i)',(2+1j)*(2-1j)==5 and (3+2j)*(3-2j)==13)
chk('3,7,11 stay prime in Z[i] (3,7,11 are 3 mod 4, no a^2+b^2)',not any(two(p) for p in(3,7,11)))
# integer points on y^2=x^3-2 (Fermat): search
pts=[(x,isqrt(x**3-2)) for x in range(2,10**5) if isqrt(x**3-2)**2==x**3-2]
chk('y^2=x^3-2 integer points x<1e5: only (3,5) (+(3,-5))',pts==[(3,5)])
chk('Pythagorean 3,4,5 / 5,12,13 lie on x^2+y^2=z^2',9+16==25 and 25+144==169)
chk('circle x^2+y^2=25 has exactly 12 lattice points',sum(1 for x in range(-5,6) for y in range(-5,6) if x*x+y*y==25)==12)
chk('Z[i] has |z|^2=a^2+b^2 and norm multiplicative',round(abs((2+1j)*(3+2j))**2)==round(abs(2+1j)**2*abs(3+2j)**2)==65)
chk('Z^5 has 2^5=32 vertices of unit hypercube; tesseract (4-cube) has 16 vertices, 32 edges',2**4==16 and 4*2**3==32)
import sys; sys.exit(0 if ok else 1)
