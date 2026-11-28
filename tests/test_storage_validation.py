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
