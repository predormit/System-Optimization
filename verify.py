"""Symbolic proof for the 64-D model, not verification of compiled machine code."""
import itertools
from collections import Counter
from functools import reduce

def require(p):
    if not p: raise ValueError('proof obligation failed')

# A symbolic value is (coefficients of the squared differences, upper bound).
# The 64 formal variables stand for independent integer terms (x_i-y_i)^2.
def add(a,b):
    bound=a[1]+b[1]
    require(bound <= 2**24)
    return a[0]+b[0],bound
def plus(xs):
    return reduce(add,xs,(Counter(),0))

for a,b in itertools.product(range(17),repeat=2):
    require(-16<=a-b<=16 and 0<=(a-b)**2<=256)
terms=[(Counter({i:1}),256) for i in range(64)]
lanes=[[(Counter(),0) for s in range(4)] for j in range(4)]
for i in range(0,64,16):
    for j in range(4):
        for s in range(4):
            lanes[j][s]=add(lanes[j][s],terms[i+4*j+s])
def pair(a,b):
    return [add(x,y) for x,y in zip(a,b)]
v=pair(pair(lanes[0],lanes[1]),pair(lanes[2],lanes[3]))
neon=add(add(v[0],v[1]),add(v[2],v[3]))
require(neon==plus(terms) and neon[1]==16384)
print('PASS: 289 scalar input pairs, 64 symbolic terms with coefficient 1, maximum 16384 < 2^24.')
print('Scope: mathematical reduction model on integer features 0..16. Assumes IEEE binary32 and the stated lane mapping.')
