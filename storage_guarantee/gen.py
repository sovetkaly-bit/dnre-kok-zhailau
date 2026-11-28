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
random.seed(11)
# 1) time-varying bounds, season totals (discrete steps)
bad=0
for _ in range(4000):
    n=random.randint(2,4); a=[random.randint(0,2) for _ in range(n)]; p=[x+random.randint(0,2) for x in a]; r=[random.randint(0,3) for _ in range(n)]
    I=random.randint(sum(a),sum(p)); D=random.randint(0,sum(r)); K=random.randint(0,9); S0=random.randint(0,K); E=random.randint(0,3)
    P,M,H=PMH(a,p,r,I,D)
    cond=S0>=max(P,D-I+E) and K>=max(M,H+E)
    bad+= cond!=run(S0,K,E,seqs(a,p,I),seqs([0]*n,r,D))
print('time-varying mismatches',bad,'/4000')
# 2) phases with own totals: recursion
bad=0
for _ in range(1500):
    S0=random.randint(0,8); K=random.randint(S0,9); E=random.randint(0,3); m=S0; ok=True; INS=[()]; OUT=[()]
    for j in range(2):
        a=random.randint(0,2); p=a+random.randint(0,2); r=random.randint(1,3); I=random.randint(2*a,2*p); D=random.randint(0,2*r)
        Rj=PMH([a]*2,[p]*2,[r]*2,I,D)[1]
        if ok and m>=Rj and K>=Rj: m=min(K-Rj,m+I-D)
        else: ok=False
        INS=[x+y for x in INS for y in seqs([a]*2,[p]*2,I)]; OUT=[x+y for x in OUT for y in seqs([0]*2,[r]*2,D)]
    bad+= (ok and m>=E)!=run(S0,K,E,INS,OUT)
print('phase recursion mismatches',bad,'/1500')
# 3) interval inputs incl. inadmissible corners
bad=0;n=0;T=10
while n<3000:
    box={k:sorted([random.randint(0,12),random.randint(0,12)]) for k in 'arp'}; box['D']=sorted([random.randint(0,90),random.randint(0,90)]); box['I']=sorted([random.randint(0,90),random.randint(0,90)])
    adm=[]
    for _ in range(400):
        q={k:random.randint(*v) for k,v in box.items()}
        if q['r']>0 and q['a']*T<=q['I']<=q['p']*T and q['D']<=q['r']*T: adm.append(q)
    if len(adm)<5: continue
    n+=1
    (a0,a1),(r0,r1),(p0,p1),(D0,D1),(I0,I1)=(box[k] for k in 'arpDI')
    Dp=min(D1,r1*T); Im=max(I0,a0*T)
    Rp=R(Dp,r1,T,a0,Im,p1)
    Ip=min(I1,p1*T); pm=max(F(p0),F(Ip,T)); ap=min(F(a1),F(Ip,T)); rm=max(F(r0),F(D0,T))
    Rm=R(D0,rm,T,ap,Ip,pm) if rm>0 else 0
    for q in adm:
        v=R(q['D'],q['r'],T,q['a'],q['I'],q['p'])
        bad+= not (Rm<=v<=Rp)
print('interval bound violations',bad,'over',n,'boxes')
