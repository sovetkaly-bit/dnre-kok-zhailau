"""Theorem 5 with the seasonal demand total fixed (a = 0): discrete check of the attainability condition."""
import random, itertools
random.seed(23)
def Rloc(I, D, h, r, p):      # exact local maximum for separate totals, unit steps, a = 0
    return max(min(D, r*l) - max(0, I - p*(h-l)) for l in range(h+1))
def MB_of(ds):
    best = c = 0
    for x in ds:
        c = max(0, c+x); best = max(best, c)
    return best
def sup_fixed(hs, r, p, Dtot):
    per = [[(D-I, Rloc(I, D, h, r, p), D) for I in range(p*h+1) for D in range(r*h+1)] for h in hs]
    best = -1
    for combo in itertools.product(*per):
        if sum(c[2] for c in combo) != Dtot: continue
        ds = [c[0] for c in combo]; loc = [c[1] for c in combo]; Mh = max(loc)
        for i in range(len(hs)):
            for k in range(i+1, len(hs)):
                Mh = max(Mh, loc[i] + sum(ds[i+1:k]) + loc[k])
        best = max(best, Mh - MB_of(ds))
    return best
inside = bad = outside = outside_below = viol = 0
for _ in range(150):
    n = random.randint(2, 3); r = p = random.randint(1, 2); hs = [2*random.randint(1, 2) for _ in range(n)]
    top = sorted(hs)[::-1]; kappa2 = r*p/(r+p); target = kappa2*(top[0]+top[1])
    need = r*p*(top[0]+top[1])/(r+p); T = sum(hs)
    Dtot = random.randint(0, r*T)
    g = sup_fixed(hs, r, p, Dtot)
    viol += g > target
    if need <= Dtot <= need + min(p, r)*(T-top[0]-top[1]):
        inside += 1; bad += g != target
    else:
        outside += 1; outside_below += g < target
print('fixed seasonal demand: inside condition', inside, 'disagreements', bad, '| upper-bound violations', viol)
print('outside condition', outside, 'of them strictly below the bound', outside_below)
# scenario (D/T = 1, T = 151 days, two 31-day months, r = 1.5)
r, D, T, h = 1.5, 151.0, 151.0, 31.0
for p in (3.0, 2.0, 1.0):
    lo = 2*r*p*h/(r+p); hi = lo + min(p, r)*(T-2*h)
    print('p = %g D/T: need %.1f <= %.0f <= %.1f ->' % (p, lo, D, hi), lo <= D <= hi)
print('p unbounded (limit): %.1f <= %.0f <= %.1f ->' % (2*r*h, D, r*T), 2*r*h <= D <= r*T)
