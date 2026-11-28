"""Theorem 3: range of required storage compatible with period totals (resolution certificate)."""
import random, itertools
from fractions import Fraction as F
from gen_lib import PMH, seqs
def need(x):  # per-series P,M,H from net withdrawals x
    n=len(x); S=[0]
    for v in x: S.append(S[-1]+v)
    return (max(S), max(S[v]-S[u] for u in range(n+1) for v in range(u,n+1)), max(S[n]-S[u] for u in range(n+1)))
random.seed(5); bad=0; N=1500; attained=0
for _ in range(N):
    m=random.randint(2,3); L=2
    a=random.randint(0,1); p=a+random.randint(0,3); r=random.randint(1,3)
    data=[(random.randint(a*L,p*L), random.randint(0,r*L)) for _ in range(m)]   # (I_j, D_j)
    info=[PMH([a]*L,[p]*L,[r]*L,I,D) for I,D in data]; d=[D-I for I,D in data]
    eP=[info[j][0]-max(0,d[j]) for j in range(m)]; eM=[info[j][1]-max(0,d[j]) for j in range(m)]; eH=[info[j][2]-max(0,d[j]) for j in range(m)]
    dP=max(eP); dH=max(eH); dM=max(eM+[eH[i]+eP[k] for i in range(m) for k in range(i+1,m)])
    B=need(d)
    per=[]
    for I,D in data:
        per.append([[o-i for i,o in zip(ins,outs)] for ins in seqs([a]*L,[p]*L,I) for outs in seqs([0]*L,[r]*L,D)])
    vals=[need(sum(c,[])) for c in itertools.product(*per)]
    for idx,delta in enumerate((dP,dM,dH)):
        lo=min(v[idx] for v in vals); hi=max(v[idx] for v in vals)
        if not (B[idx]<=lo and hi<=B[idx]+delta): bad+=1
    # sharp constant kappa = u*v/(u+v), u=max(r-a,0), v=p
    u=max(r-a,0); k=F(u*p,u+p) if u+p else 0
    if max(eP+eM+eH) > k*L: bad+=1
print('Theorem 3 violations',bad,'over',N,'cases')
# attainment of 2*h*kappa: two identical balanced periods
for u_r,a,p in ((3,0,3),(2,0,2),(4,1,3),(5,2,2)):
    u=u_r-a; kap=F(u*p,u+p); ell=F(p,u+p); V=u_r*ell   # period length 1
    H_=min(V,u_r*ell)-max(a*ell, V-p*(1-ell))
    print('r,a,p',u_r,a,p,'e at l* =',H_,'kappa=',kap, 'admissible', a<=V<=min(p,u_r))
# scenario: aggregation width 2*h*kappa (m3), k=1.5
D=762700; T=151*86400; r=1.5*D/T
for lab,h in (('month31',31*86400),('10 days',10*86400),('day',86400)):
    for p in (None,2*D/T):
        kap=r if p is None else r*p/(r+p)
        print(lab,'p unbounded' if p is None else 'p=2D/T', round(2*h*kap), round(2*h*kap/234590,3))
print('h for eps=10% of 234590, p unbounded (days):', 0.1*234590/(2*r)/86400, ' p=2D/T:', 0.1*234590/(2*r*(2*D/T)/(r+2*D/T))/86400)
