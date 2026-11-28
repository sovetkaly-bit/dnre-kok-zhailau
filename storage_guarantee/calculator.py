"""Storage calculator.  Usage:
    python calculator.py periods.csv --S0 234590 --K 234590 [--E 0]
CSV columns: name,h,I,D,a,r,p (bounds constant within each period)
h - period length; I, D - inflow and demand totals; a, p - lower and upper inflow rate bounds;
r - upper withdrawal rate bound. Rates are volume per unit of h. Empty p = no refill bound."""
import argparse, csv, math, sys
from fractions import Fraction as F
from resolution import certificate, weights, worst_case_width, local_max, critical_interval, failure_reason

def up(x):
    """a requirement is printed rounded upwards, so that the printed value is itself sufficient"""
    return math.ceil(x * 10) / 10

def read(path):
    out = []
    with open(path, newline='', encoding='utf-8-sig') as fh:
        for n, row in enumerate(csv.DictReader(fh), 2):
            q = {'name': row['name']}
            for key in ('h', 'I', 'D', 'a', 'r', 'p'):
                text = (row[key] or '').strip()
                if not text:
                    if key != 'p':
                        raise ValueError('line %d: %s is missing (no value is assumed)' % (n, key))
                    q[key] = None
                else:
                    q[key] = F(text)
            try:
                local_max(q)
            except AssertionError:
                raise ValueError('line %d: totals are not admissible under the declared bounds' % n)
            out.append(q)
    if not out:
        raise ValueError('no periods')
    return out

def main(argv=None):
    ap = argparse.ArgumentParser(description='Required storage and verdict from period totals')
    ap.add_argument('periods'); ap.add_argument('--S0', required=True, type=F)
    ap.add_argument('--K', required=True, type=F); ap.add_argument('--E', default=F(0), type=F)
    args = ap.parse_args(argv)
    try:
        ps = read(args.periods)
        if not (0 <= args.S0 <= args.K and args.E >= 0):
            raise ValueError('need 0 <= S0 <= K and E >= 0')
        c = certificate(ps, args.S0, args.K, args.E)
    except (ValueError, KeyError) as err:
        print('input error:', err); return 2
    w = weights(ps)
    print('%-12s %14s %14s' % ('period', 'local max', 'weight'))
    for q, wj in zip(ps, w):
        print('%-12s %14.1f %14.1f' % (q['name'], float(local_max(q)[0]), float(wj)))
    print('capacity from period balances MB = %.1f' % float(c['MB']))
    print('guaranteed capacity term Mh     = %.1f' % float(c['Mh']))
    print('required initial storage        = %.1f' % up(c['S0_required']))
    print('required capacity               = %.1f' % up(c['K_required']))
    for label, have, need in (('initial storage', args.S0, c['S0_required']), ('capacity', args.K, c['K_required'])):
        gap = have - need
        side = 'margin' if gap >= 0 else 'shortfall'
        value = math.floor(gap * 10) / 10 if gap >= 0 else up(-gap)
        print('%s to PASS, %s = %.1f' % (side, label, value))
    _, i, k = critical_interval(ps)
    if i is None:
        print('critical interval: none (no within-period or cumulative deficit)')
    elif i == k:
        print('critical interval for Mh: inside %s' % ps[i]['name'])
    else:
        print('critical interval for Mh: end of %s to start of %s' % (ps[i]['name'], ps[k]['name']))
    if all(F(q['a']) <= F(q['r']) and (q['p'] is None or q['a'] <= q['p']) for q in ps):
        top = sorted(range(len(ps)), key=lambda j: w[j], reverse=True)[:2]
        print('worst-case range over all totals = %.1f; controlling periods: %s' % (float(worst_case_width(ps)), ', '.join(ps[j]['name'] for j in top)))
    print('VERDICT:', c['verdict'])
    if c['verdict'] == 'FAIL':
        j, missing = failure_reason(ps, args.S0, args.K, args.E)
        where = 'end storage below E' if j is None else 'shortage by the end of %s' % ps[j]['name']
        print('reason: even constant rates give %s; amount = %.1f' % (where, up(missing)))
    elif c['verdict'] == 'INDETERMINATE':
        print('reason: the outcome depends on the unknown order of flows within periods')
    return 0

if __name__ == '__main__':
    sys.exit(main())
