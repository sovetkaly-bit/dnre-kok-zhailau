# brute check: end-storage corollary and monotonicity (interval inputs)
import random, itertools
from fractions import Fraction as F
from envelope_core import required_stock as R
def brute_ok(n,r,a,p,D,I,S0,K,E):
    ins=[c for c in itertools.product(range(a,p+1),repeat=n) if sum(c)==I]
    outs=[c for c in itertools.product(range(0,r+1),repeat=n) if sum(c)==D]
    for i in ins:
        for o in outs:
            s=S0
            for x,y in zip(i,o):
                s=min(K,s+x-y)
                if s<0: return False
            if s<E: return False
    return True
random.seed(7); tot=exact=bad=0
while tot<1500:
    n=random.randint(2,4); r=random.randint(1,4); a=random.randint(0,2); p=a+random.randint(0,3)
    D=random.randint(0,r*n); I=random.randint(a*n,p*n); K=random.randint(0,9); S0=random.randint(0,K); E=random.randint(0,3)
    Rs=R(D,r,n,a,I,p); cond = S0>=Rs and S0>=D-I+E and K>=Rs+E
    got=brute_ok(n,r,a,p,D,I,S0,K,E); tot+=1
    # grid-aligned breakpoints
    pts=[F(D,r)]+([F(p*n-I,p-a)] if p>a else [])
    grid=all(x.denominator==1 for x in pts)
    if cond and not got: bad+=1
    if grid:
        exact+=1
        if cond!=got: bad+=1
print('endstorage cases',tot,'grid',exact,'mismatch',bad)
m=0
for _ in range(20000):
    T=10; r=F(random.randint(1,20)); D=F(random.randint(0,int(r*T))); a=F(random.randint(0,5)); p=a+random.randint(0,10); I=F(random.randint(int(a*T),int(p*T)))
    base=R(D,r,T,a,I,p)
    for key,val,sign in (('D',D+1,1),('r',r+1,1),('p',p+1,1),('a',a+F(1,2),-1),('I',I+1,-1)):
        q=dict(D=D,r=r,a=a,I=I,p=p); q[key]=val
        if q['D']>q['r']*T or not q['a']*T<=q['I']<=q['p']*T: continue
        if sign*(R(q['D'],q['r'],T,q['a'],q['I'],q['p'])-base)<0: m+=1
print('monotonicity violations',m)
