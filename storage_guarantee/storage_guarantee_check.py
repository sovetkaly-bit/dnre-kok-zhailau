"""Constant rate bounds: threshold R* against exhaustive enumeration and the floor-only closed form."""
from fractions import Fraction as F
import itertools, random
from envelope_core import required_stock, INF
def comps(total,n,lo,hi):
    if n==0:
        if total==0: yield ()
        return
    for x in range(lo,min(hi,total)+1):
        for rest in comps(total-x,n-1,lo,hi): yield (x,)+rest
def brute(D,r,T,a,I,p,K):
    """exact minimal initial stock over all integer slot profiles, with spill at K"""
    ins=list(comps(I,T,a,p)); dem=list(comps(D,T,0,r))
    for S0 in range(0,K+1):
        ok=True
        for q in ins:
            for d in dem:
                s=S0
                for x,y in zip(q,d):
                    s=min(K,s+x-y)
                    if s<0: ok=False;break
                if not ok:break
            if not ok:break
        if ok: return S0
    return None
random.seed(7); n=mis=ongrid=0; ex=[]
while n<1500:
    T=random.randint(1,5); r=random.randint(1,4); p=random.randint(1,4); a=random.randint(0,p)
    I=random.randint(a*T,p*T); D=random.randint(0,r*T); K=random.randint(0,12)
    R=required_stock(D,r,T,a,I,p); got=brute(D,r,T,a,I,p,K); n+=1
    # integer grid: continuous worst case is attained on slots when kinks are integers
    integral = (D % r==0) and (p==a or (p*T-I)%(p-a)==0)
    pred = R if R<=K else None
    ongrid += integral
    if integral and pred!=got: mis+=1; ex.append((D,r,T,a,I,p,K,R,got))
    if not integral and got is not None and got>R+1e-9 and R<=K: mis+=1; ex.append(('upper',D,r,T,a,I,p,K,R,got))
print('random cases',n,'of them with breakpoints on the grid',ongrid,'mismatches',mis,ex[:5])
# floor-only closed form R* = D*max(0,1-a/r)
for _ in range(3000):
    T=random.randint(1,50); r=random.randint(1,50); D=random.randint(0,r*T); a=random.randint(0,60)
    assert required_stock(D,r,T,a)==F(D)*max(F(0),1-F(a,r))
print('floor-only closed form ok')
