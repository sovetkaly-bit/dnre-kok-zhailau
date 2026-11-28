"""Mutation check: deliberately wrong formulas must be rejected by the stress tests."""
import random
from fractions import Fraction as F
import resolution as R, stress as S

orig = dict(local_max=R.local_max, ranges=R.ranges, wcw=R.worst_case_width, kappa=R.kappa)

def use(**kw):
    for name, fn in kw.items():
        setattr(R, name, fn); 
        if hasattr(S, name): setattr(S, name, fn)

def restore():
    use(local_max=orig['local_max'], ranges=orig['ranges'], worst_case_width=orig['wcw'], kappa=orig['kappa'])

def no_cross_period(ps):                 # Mh ignores intervals that cross a period boundary
    z = orig['ranges'](ps); z['Mh'] = max([z['MB']] + [orig['local_max'](q)[0] for q in ps]); return z

def no_refill_limit(q):                  # local maximum that forgets the finite refill rate
    h, D, a, r = q['h'], q['D'], q['a'], q['r']
    return max((min(D, r*l) - a*l, l) for l in [F(0), h] + ([D/r] if r else []) if 0 <= l <= h)

def one_longest(ps):                     # width taken from the largest weight only
    return max(R.weights(ps))

def twice_longest(ps):                   # width taken as twice the largest weight
    return 2 * max(R.weights(ps))

def arithmetic_kappa(a, r, p):           # (u+v)/4 instead of uv/(u+v)
    return (max(F(r)-F(a), 0) + F(p)) / 4

tests = [
    ('Mh without boundary-crossing intervals', dict(ranges=no_cross_period), lambda: S.t_bounds(1500, 20)[1] + S.t_attain(1500)[1]),
    ('local maximum without the refill limit', dict(local_max=no_refill_limit), lambda: S.t_attain(1500)[1]),
    ('width from the single largest weight', dict(worst_case_width=one_longest), lambda: sum(S.t_weights(1500)[1:])),
    ('width as twice the largest weight', dict(worst_case_width=twice_longest), lambda: sum(S.t_weights(1500)[1:])),
    ('arithmetic instead of harmonic combination', dict(kappa=arithmetic_kappa), lambda: sum(S.t_weights(1500)[1:])),
]
caught = 0
for label, patch, run in tests:
    random.seed(99); use(**patch)
    try:
        hits = run()
    except AssertionError:
        hits = 'assertion'
    finally:
        restore()
    ok = hits == 'assertion' or hits > 0
    caught += ok
    print(('CAUGHT ' if ok else 'MISSED ') + label, '->', hits)
print('mutants caught %d of %d' % (caught, len(tests)))
