"""Exact storage-requirement ranges from period totals (reference implementation).
Each period: dict(h, I, D, a, r, p) with a <= inflow rate <= p, 0 <= withdrawal rate <= r.
p may be None (no refill bound; maxima are then suprema)."""
from fractions import Fraction as F

def local_max(q):
    """Largest net withdrawal over a part of one period and the length where it is reached."""
    h, I, D, a, r, p = (None if q[k] is None else F(q[k]) for k in ('h', 'I', 'D', 'a', 'r', 'p'))
    assert h > 0 and a >= 0 and r >= 0 and 0 <= D <= r * h and a * h <= I and (p is None or (a <= p and I <= p * h)), 'inadmissible totals'
    def G(l):
        tail = F(0) if p is None else I - p * (h - l)
        floor = a * l
        if p is None:                      # supremum: the whole total may arrive just outside the part
            floor = I if l == h else a * l
        return min(D, r * l) - max(floor, tail)
    pts = {F(0), h}
    if r > 0: pts.add(D / r)
    if p is not None and p != a:
        pts.add((p * h - I) / (p - a))
    best, at = max((G(l), l) for l in pts if 0 <= l <= h)
    if p is None:                          # limit l -> h from below
        lim = min(D, r * h) - a * h
        if lim > best: best, at = lim, h
    return best, at

def ranges(periods):
    """PB, MB, HB (from period balances) and Ph, Mh, Hh (largest compatible values); linear time."""
    PB = MB = HB = Ph = Mh = F(0)
    run = F(0); cum = F(0); low = F(0); tail_g = None
    loc = []
    for q in periods:
        e, _ = local_max(q)
        loc.append(e); d = F(q['D']) - F(q['I'])
        Ph = max(Ph, cum + e)
        Mh = max(Mh, e) if tail_g is None else max(Mh, e, tail_g + e)
        tail_g = e if tail_g is None else max(tail_g + d, e)
        cum += d; PB = max(PB, cum); low = min(low, cum); MB = max(MB, cum - low)
    Hh = F(0); after = F(0)
    for q, e in zip(reversed(periods), reversed(loc)):
        Hh = max(Hh, e + after); HB = max(HB, after)
        after += F(q['D']) - F(q['I'])
    HB = max(HB, after)
    return dict(PB=PB, MB=MB, HB=HB, Ph=Ph, Mh=Mh, Hh=Hh)

def certificate(periods, S0, K, E=0):
    """Verdict over all chronologies compatible with the period totals."""
    S0, K, E = F(S0), F(K), F(E); assert 0 <= S0 <= K and E >= 0
    z = ranges(periods)
    net = sum(F(q['D']) - F(q['I']) for q in periods)
    S0_req = max(z['Ph'], net + E); K_req = max(z['Mh'], z['Hh'] + E)
    if S0 >= S0_req and K >= K_req:
        verdict = 'PASS'
    else:                                   # most favourable chronology: constant rates in each period
        s = S0; ok = True
        for q in periods:
            const_i, const_d = F(q['I']) / F(q['h']), F(q['D']) / F(q['h'])
            assert F(q['a']) <= const_i and const_d <= F(q['r'])
            s = min(K, s + F(q['I']) - F(q['D'])); ok = ok and s >= 0
        verdict = 'INDETERMINATE' if ok and s >= E else 'FAIL'
    return dict(z, S0_required=S0_req, K_required=K_req, verdict=verdict)

def kappa(a, r, p):
    u = max(F(r) - F(a), 0)
    if p is None: return u
    v = F(p)
    return u * v / (u + v) if u + v else F(0)

def weights(periods):
    """Resolution weight w_j = kappa_j * h_j of each period."""
    return [kappa(q['a'], q['r'], q['p']) * F(q['h']) for q in periods]

def worst_case_width(periods):
    """Theorem 5: largest capacity range over admissible totals = sum of the two largest weights
    (requires a_j <= min(r_j, p_j) in every period)."""
    return sum(sorted(weights(periods), reverse=True)[:2])
