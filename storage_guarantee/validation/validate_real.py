"""Validation on observed series following PROTOCOL.md.
Input CSV: basin,time,q   (time = ISO hour; q = discharge in a consistent volume-per-hour unit; empty = missing).
Usage: python validate_real.py series.csv results.csv"""
import csv, sys, statistics
from datetime import datetime, timedelta
from fractions import Fraction as F
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from resolution import ranges, certificate, weights, worst_case_width

DAYS = 151
SEASONS = {'cold': (11, 1), 'warm': (5, 1)}
PLANS = {'season': [151], 'five': [30]*4 + [31], 'ten': [15]*9 + [16], 'fifteen': [10]*14 + [11], 'daily': [1]*151}
SCALE = 10**6          # values are rounded once to 1e-6 and then treated exactly (integers)

def load(path):
    data = {}
    with open(path, newline='') as fh:
        for row in csv.DictReader(fh):
            v = row['q'].strip()
            if v and float(v) >= 0:
                data.setdefault(row['basin'], {})[datetime.fromisoformat(row['time'])] = round(float(v) * SCALE)
    return data

def season_values(series, year, month, day):
    t = datetime(year, month, day)
    out = []
    for _ in range(DAYS * 24):
        if t not in series: return None
        out.append(series[t]); t += timedelta(hours=1)
    return out

def requirement(q, demand):
    """largest cumulative shortfall over any interval; demand is a Fraction per hour"""
    num, den = demand.numerator, demand.denominator
    run = best = 0
    for v in q:
        run = max(0, run + num - v * den); best = max(best, run)
    return F(best, den)

def supplied(q, demand, S0, K):
    s = F(S0)
    for v in q:
        s = min(F(K), s + v - demand)
        if s < 0: return False
    return True

def periods(q, plan, demand, a, r, p):
    out, i = [], 0
    for days in PLANS[plan]:
        h = days * 24
        out.append(dict(h=h, I=sum(q[i:i+h]), D=demand*h, a=a, r=r, p=p)); i += h
    assert i == len(q)
    return out

def evaluate(data):
    rows = []
    for basin, series in sorted(data.items()):
        years = sorted({t.year for t in series})
        for season, (m, d) in SEASONS.items():
            good = [(y, q) for y in years if (q := season_values(series, y, m, d)) is not None]
            ncal = len(good) // 2
            if ncal < 2 or len(good) - ncal < 2:
                rows.append(dict(basin=basin, season=season, status='too few complete seasons: %d' % len(good))); continue
            cal, test = good[:ncal], good[ncal:]
            mean = F(sum(sum(q) for _, q in cal), ncal * DAYS * 24)
            if mean == 0:
                rows.append(dict(basin=basin, season=season, status='zero calibration flow')); continue
            a_cal = min(min(q) for _, q in cal); p_cal = max(max(q) for _, q in cal)
            for alpha in (F(1, 2), F(4, 5), F(1)):
                demand = alpha * mean; D = demand * DAYS * 24
                K = statistics.median_low([requirement(q, demand) for _, q in cal])
                for k in (F(1), F(3, 2)):
                    r = k * demand
                    for year, q in test:
                        M = requirement(q, demand)
                        for variant, a, p in (('calibrated', a_cal, p_cal), ('own season', min(q), max(q))):
                            bad = sum(1 for v in q if v < a or v > p)
                            for plan in PLANS:
                                row = dict(basin=basin, season=season, year=year, alpha=float(alpha), k=float(k),
                                           bounds=variant, plan=plan, violated_hours=bad, M_over_D=float(M / D))
                                if bad:
                                    # totals may be inadmissible under violated bounds: certificate not applicable
                                    row['status'] = 'bounds violated'
                                    ps = periods(q, plan, demand, a, r, p)
                                    try:
                                        c = certificate(ps, K, K)
                                    except AssertionError:
                                        rows.append(row); continue
                                else:
                                    row['status'] = 'bounds hold'
                                    ps = periods(q, plan, demand, a, r, p)
                                    c = certificate(ps, K, K)
                                ok = supplied(q, demand, K, K)
                                uni = None
                                if all(x['a'] <= x['r'] for x in ps):
                                    uni = min(worst_case_width(ps), D)
                                row.update(MB_over_D=float(c['MB'] / D), Mh_over_D=float(c['Mh'] / D),
                                           contained=int(c['MB'] <= M <= c['Mh']),
                                           universal_over_D='' if uni is None else float(uni / D),
                                           verdict=c['verdict'], actually_supplied=int(ok),
                                           contradiction=int((c['verdict'] == 'PASS' and not ok) or (c['verdict'] == 'FAIL' and ok)))
                                rows.append(row)
    return rows

FIELDS = ['basin','season','year','alpha','k','bounds','plan','status','violated_hours','M_over_D','MB_over_D',
          'Mh_over_D','contained','universal_over_D','verdict','actually_supplied','contradiction']

def main(src, dst):
    rows = evaluate(load(src))
    with open(dst, 'w', newline='') as fh:
        w = csv.DictWriter(fh, FIELDS); w.writeheader(); w.writerows(rows)
    print('rows', len(rows))
    held = [r for r in rows if r.get('status') == 'bounds hold']
    print('rows with valid bounds', len(held), '| containment failures', sum(1 - r['contained'] for r in held),
          '| contradictions', sum(r['contradiction'] for r in held))

if __name__ == '__main__':
    main(*sys.argv[1:])
