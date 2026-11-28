"""Validation code on a small synthetic series, and consistency of the published result table."""
import csv
import pathlib
import sys
from datetime import datetime, timedelta
from fractions import Fraction as F

DIR = pathlib.Path(__file__).resolve().parents[1] / 'storage_guarantee'
sys.path.insert(0, str(DIR))
sys.path.insert(0, str(DIR / 'validation'))
import validate_real as v  # noqa: E402


def test_requirement_matches_one_hour_periods():
    q = [3, 0, 0, 5, 1, 0, 9, 0, 0, 0]
    demand = F(2)
    periods = [dict(h=1, I=x, D=demand, a=x, r=demand, p=x) for x in q]
    assert v.requirement(q, demand) == v.ranges(periods)['Mh'] == v.ranges(periods)['MB']


def test_missing_hour_drops_season():
    start = datetime(2001, 5, 1)
    series = {start + timedelta(hours=i): 1 for i in range(v.DAYS * 24)}
    assert len(v.season_values(series, 2001, 5, 1)) == v.DAYS * 24
    del series[start + timedelta(hours=100)]
    assert v.season_values(series, 2001, 5, 1) is None


def test_published_results_are_consistent():
    with open(DIR / 'validation' / 'results.csv', newline='') as fh:
        rows = [r for r in csv.DictReader(fh) if r['year']]
    own = [r for r in rows if r['bounds'] == 'own season']
    assert len(own) == 150 and all(r['contained'] == '1' and r['contradiction'] == '0' for r in own)
    calibrated = [r for r in rows if r['bounds'] == 'calibrated']
    assert len(calibrated) == 150 and all(int(r['violated_hours']) > 0 for r in calibrated)


def test_no_pass_and_failures_without_valid_bounds():
    with open(DIR / 'validation' / 'results.csv', newline='') as fh:
        rows = [r for r in csv.DictReader(fh) if r['year']]
    assert not any(r['verdict'] == 'PASS' for r in rows)
    assert all(r['actually_supplied'] == '0' for r in rows if r['bounds'] == 'own season')


def test_failing_balance_recursion_needs_no_rate_bounds():
    """if the period-balance recursion fails, the hourly series fails too, for any block division"""
    import random
    rng = random.Random(7)
    for _ in range(3000):
        q = [rng.randint(0, 6) for _ in range(12)]
        demand, K = F(rng.randint(1, 4)), rng.randint(0, 10)
        s, balance_ok = F(K), True
        for i in range(0, 12, 4):
            s = min(F(K), s + sum(q[i:i + 4]) - 4 * demand)
            balance_ok = balance_ok and s >= 0
        if not balance_ok:
            assert not v.supplied(q, demand, K, K)
