"""Required guaranteed stock R* for one season with aggregated data.
Inflow rate in [a,p], withdrawal rate in [0,r], totals I (optional) and D, duration T."""
from fractions import Fraction as F
INF=None
def required_stock(D,r,T,a=0,I=INF,p=INF):
    D,r,T,a=map(F,(D,r,T,a))
    assert D<=r*T
    def inflow_min(l):
        v=a*l
        if I is not INF:
            if p is INF: v=max(v, F(I) if l==T else v)
            else: v=max(v, F(I)-F(p)*(T-l))
        return v
    pts={F(0),T,D/r}
    if I is not INF and p is not INF and F(p)!=a:
        k=(F(p)*T-F(I))/(F(p)-a)          # kink of inflow_min
        if 0<=k<=T: pts.add(k)
    return max(min(D,r*l)-inflow_min(l) for l in pts)
