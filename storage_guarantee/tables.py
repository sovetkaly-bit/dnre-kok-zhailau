"""Numbers for the observation-plan, seasonal-weight and certificate tables (calculation parameters)."""
import math
from fractions import Fraction as F
from resolution import kappa, weights, worst_case_width, certificate, ranges, local_max

D = F(151*2700 + 355000); T = 151; Dm = D / T          # volumes in m3, time in days
MONTHS = [('Nov', 30), ('Dec', 31), ('Jan', 31), ('Feb', 28), ('Mar', 31)]

def plan(lengths, r=F(3, 2)*Dm, p=2*Dm):
    """largest capacity range for periods of the given lengths, common bounds"""
    return worst_case_width([dict(h=h, a=0, r=r, p=p) for h in lengths])

def equal(n):
    q, s = divmod(T, n); return [q+1]*s + [q]*(n-s)

def daily_months(names):
    out = []
    for m, h in MONTHS: out += [1]*h if m in names else [h]
    return out

PLANS = [
    ('one seasonal total', [151]),
    ('two nearly equal periods', equal(2)),
    ('three nearly equal periods', equal(3)),
    ('five calendar months', [h for _, h in MONTHS]),
    ('months, December by days', daily_months(['Dec'])),
    ('months, December and January by days', daily_months(['Dec', 'Jan'])),
    ('months, three 31-day months by days', daily_months(['Dec', 'Jan', 'Mar'])),
    ('ten half-months', [15, 15, 16, 15, 16, 15, 14, 14, 16, 15]),
    ('ten nearly equal periods', equal(10)),
    ('fifteen nearly equal periods', equal(15)),
    ('daily', [1]*151),
]

def plan_rows():
    rows = []
    for name, ls in PLANS:
        assert sum(ls) == T
        top = sorted(ls, reverse=True)[:2]
        rows.append((name, len(ls), sum(top), round(float(plan(ls))), round(float(plan(ls, p=None)))))
    return rows

# hypothetical seasonal bounds: peak withdrawal factor by month, one refill bound
K_MONTH = [F(6, 5), F(3, 2), F(2), F(2), F(1)]

def seasonal_rows():
    ps = [dict(h=h, a=0, r=k*Dm, p=2*Dm) for (m, h), k in zip(MONTHS, K_MONTH)]
    return [(m, h, float(k), round(float(w))) for (m, h), k, w in zip(MONTHS, K_MONTH, weights(ps))], ps

# hypothetical certificate: monthly demand = domestic use + snowmaking water spread by days, inflow = 1.25 x demand
def monthly_periods(p_factor, ratio=F(5, 4)):
    out = []
    for m, h in MONTHS:
        Dj = 2700*h + F(355000)*h/151
        out.append(dict(h=h, I=ratio*Dj, D=Dj, a=0, r=F(3, 2)*Dm, p=p_factor*Dm))
    return out

def season_period(p_factor, ratio=F(5, 4)):
    return [dict(h=151, I=ratio*D, D=D, a=0, r=F(3, 2)*Dm, p=p_factor*Dm)]

if __name__ == '__main__':
    print('PLANS name | values | two longest (days) | width p=2D/T | width p unbounded')
    for row in plan_rows(): print(*row, sep=' | ')
    rows, ps = seasonal_rows()
    print('SEASONAL month | days | k | weight'); 
    for row in rows: print(*row, sep=' | ')
    print('largest range, two largest weights:', round(float(worst_case_width(ps))))
    for pf in (F(3, 2), F(2), F(3)):
        for lab, ps in (('season totals', season_period(pf)), ('monthly totals', monthly_periods(pf))):
            c = certificate(ps, 234590, 234590, 0)
            print('CERT p=%s D/T %-14s MB %d Mh %d Hh %d S0req %d Kreq %d %s' % (float(pf), lab, round(float(c['MB'])), round(float(c['Mh'])), round(float(c['Hh'])), math.ceil(c['S0_required']), math.ceil(c['K_required']), c['verdict']))
    print('WORKED month | h | I | D | weight | local max | balance | Ph so far | Mh so far (m3, rounded up)')
    ps = monthly_periods(F(2))
    for n, ((m, h), q, w) in enumerate(zip(MONTHS, ps, weights(ps)), 1):
        z = ranges(ps[:n])
        print(m, h, round(float(q['I'])), round(float(q['D'])), round(float(w)), math.ceil(local_max(q)[0]), round(float(q['D'] - q['I'])), math.ceil(z['Ph']), math.ceil(z['Mh']), sep=' | ')
