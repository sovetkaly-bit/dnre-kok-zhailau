import random, itertools
from fractions import Fraction as F
from envelope_core import required_stock as R
def G(i,j,a,p,r,I,D):
    inJa=sum(a[i:j]); inJr=sum(r[i:j]); outp=sum(p)-sum(p[i:j])
    return min(D,inJr)-max(inJa,I-outp)
def PMH(a,p,r,I,D):
    n=len(a)
    P=max(G(0,j,a,p,r,I,D) for j in range(n+1)); H=max(G(i,n,a,p,r,I,D) for i in range(n+1))
    M=max(G(i,j,a,p,r,I,D) for i in range(n+1) for j in range(i,n+1))
    return P,M,H
def seqs(lo,hi,tot): return [c for c in itertools.product(*[range(l,h+1) for l,h in zip(lo,hi)]) if sum(c)==tot]
def run(S0,K,E,ins,outs):
    for i in ins:
        for o in outs:
            s=S0
            for x,y in zip(i,o):
                s=min(K,s+x-y)
                if s<0: return False
            if s<E: return False
    return True
