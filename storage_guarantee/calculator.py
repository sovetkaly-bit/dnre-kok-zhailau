"""Storage calculator.  Usage:
    python calculator.py periods.csv --S0 234590 --K 234590 [--E 0]
CSV columns: name,h,I,D,a,r,p
h - period length; I, D - inflow and demand totals; a, p - lower and upper inflow rate bounds;
r - upper withdrawal rate bound. Rates are volume per unit of h. Empty p = no refill bound."""
import argparse, csv, sys
from fractions import Fraction as F
from resolution import certificate, weights, worst_case_width, local_max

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
    print('required initial storage        = %.1f' % float(c['S0_required']))
    print('required capacity               = %.1f' % float(c['K_required']))
    if all(F(q['a']) <= F(q['r']) and (q['p'] is None or q['a'] <= q['p']) for q in ps):
        top = sorted(range(len(ps)), key=lambda j: w[j], reverse=True)[:2]
        print('worst-case range over all totals = %.1f; controlling periods: %s' % (float(worst_case_width(ps)), ', '.join(ps[j]['name'] for j in top)))
    print('VERDICT:', c['verdict'])
    return 0

if __name__ == '__main__':
    sys.exit(main())
