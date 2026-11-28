"""Checks of the net-balance corollary and Theorem 5 (observation grid), integer unit-step form."""
import random, itertools
random.seed(17)
def PMH(q):
    n=len(q); P=max([0]+[sum(q[:k]) for k in range(1,n+1)]); H=max([0]+[sum(q[k:]) for k in range(n)])
    M=0;c=0
    for x in q: c=max(0,c+x); M=max(M,c)
    return P,M,H
def Rnet(d,h,u,v): return max(min(u*l, d+v*(h-l)) for l in range(h+1))
# 1) net-balance data only: exact maxima by enumeration
bad=0;N1=0
for _ in range(1500):
    u=random.randint(1,3); v=random.randint(1,3); h=random.randint(1,4)
    d=random.randint(-v*h,u*h)
    seqs=[s for s in itertools.product(range(-v,u+1),repeat=h) if sum(s)==d]
    ex=[max(PMH(s)[i] for s in seqs) for i in range(3)]
    N1+=1; bad+= ex!=[Rnet(d,h,u,v)]*3
print('net-balance corollary: cases',N1,'disagreements',bad)
# 2) separate totals never exceed the net-balance value
bad=0;N2=0
for _ in range(3000):
    a=random.randint(0,2); r=random.randint(1,5); p=random.randint(max(a,1),5); h=random.randint(1,5)
    I=random.randint(a*h,p*h); D=random.randint(0,r*h); u=max(r-a,0)
    sep=max(min(D,r*l)-max(a*l,I-p*(h-l)) for l in range(h+1))
    N2+=1; bad+= sep>Rnet(D-I,h,u,p) if D-I<=u*h else 0
print('separate totals vs net value: cases',N2,'violations',bad)
# 3) Theorem 5: exact supremum over all period totals on a grid
def sup_gap(hs,u,v):
    best=0
    for ds in itertools.product(*[range(-v*h,u*h+1) for h in hs]):
        loc=[Rnet(d,h,u,v) for d,h in zip(ds,hs)]
        n=len(hs); MB=PMH(ds)[1]
        Mh=max(loc)
        for i in range(n):
            for k in range(i+1,n):
                Mh=max(Mh,loc[i]+sum(ds[i+1:k])+loc[k])
        best=max(best,Mh-MB)
    return best
bad=0;viol=0;N3=0;Neq=0
for _ in range(400):
    n=random.randint(1,4); u=v=random.randint(1,2); hs=[2*random.randint(1,3) for _ in range(n)]
    top=sorted(hs)[::-1]; target=u*v*(top[0]+(top[1] if n>1 else 0))/(u+v)
    g=sup_gap(hs,u,v); N3+=1; bad+= g!=target
print('Theorem 5, grids with attainable switching points: cases',N3,'disagreements',bad)
bad=0;N4=0
for _ in range(400):
    n=random.randint(1,4); u=random.randint(1,3); v=random.randint(1,3); hs=[random.randint(1,3) for _ in range(n)]
    top=sorted(hs)[::-1]; target=u*v*(top[0]+(top[1] if n>1 else 0))/(u+v)
    N4+=1; bad+= sup_gap(hs,u,v)>target+1e-9
print('Theorem 5, upper bound on arbitrary grids: cases',N4,'violations',bad)
