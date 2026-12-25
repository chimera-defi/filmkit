"""Direct checks of the displayed finite sets and formulas. Global finiteness needs the cited proofs."""
from itertools import product
from math import isclose, cos, sin, pi
signs=list(product((-1,1), repeat=4))
edges=[(i,j) for i in signs for j in signs if i<j and sum(x!=y for x,y in zip(i,j))==1]
assert (len(signs),len(edges))==(16,32)
for a,b,n in [(2,1,5),(3,2,13)]:
    assert complex(a,b)*complex(a,-b)==a*a+b*b==n
assert {i**2%4 for i in range(4)}=={0,1}
window=list(product(range(-5,6),repeat=2))
for n,expected in [(3,0),(5,8),(7,0),(13,8),(25,12)]:
    pts=[p for p in window if p[0]**2+p[1]**2==n]
    assert len(pts)==expected
    print('circle',n,pts)
for b,expected in [(-2,2),(1,5),(2,2),(3,2),(4,2)]:
    pts=[p for p in window if p[0]**3+b==p[1]**2]
    assert len(pts)==expected
    print('cubic',b,pts)
assert isclose(sum([.133,-.287,.351,-.089,-.108]),0,abs_tol=1e-14)
V=[(cos(2*k*pi/5),sin(2*k*pi/5)) for k in range(5)]
assert len({round(abs(a*d-b*c),8) for i,(a,b) in enumerate(V) for c,d in V[:i]})==2
print('Verified cube incidence, conjugate products, residues, window counts, shifts, and both rhombus angles.')
