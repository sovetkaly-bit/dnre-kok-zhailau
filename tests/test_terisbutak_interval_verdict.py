import calendar
import importlib.util
import itertools
import math
from fractions import Fraction
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "interval_verdict", Path(__file__).resolve().parents[1] / "terisbutak" / "interval_verdict.py")
iv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(iv)


def test_observed_summary():
    s = iv.summary(iv.load())
    assert s["days"] == 1461
    assert s["days_below_1968"] == 0
    assert s["winter_days"] == 605
    assert s["year_min"] == {"2020": 0.33, "2021": 0.37, "2022": 0.23, "2023": 0.18}
    assert s["days_at_018"] == 4
    assert s["calendar_2023_below"] == (151, 151)
    assert s["season_2022_23_below"] == (115, 151)


def test_thresholds():
    got = [(d, a, b) for d, _, a, b in iv.thresholds()]
    assert got == [(1250, 0.1255, 0.0415), (1742, 0.1198, 0.0358),
                   (2700, 0.1087, 0.0247), (4303, 0.0901, 0.0061)]


def test_unknown_bounds_never_give_that_verdict():
    for d in iv.DEMANDS:
        assert iv.verdict(d / 86400, *iv.interval(0.140, None, 0.0, None)) == "INDETERMINATE"


def test_developer_eco_value_gives_no_pass():
    low, high = iv.interval(0.140, None, 0.164, 0.164)
    assert low == 0.0 and math.isinf(high)


def test_property_wrong_verdict_iff_cap_outside_interval():
    """Синтетическая проверка на целочисленной сетке (точные сравнения)."""
    grid = range(0, 13)
    for low, high in itertools.combinations_with_replacement(grid, 2):
        for cap in grid:
            wrong = False
            for half in range(1, 2 * 14):      # W > 0 с шагом 0.5
                w = half / 2
                v = iv.verdict(w, low, high)
                wrong |= (v == "PASS" and w >= cap) or (v == "FAIL" and w <= cap)
            assert wrong == (not low <= cap <= high), (low, high, cap)


def test_equality_with_decimal_bounds_is_indeterminate():
    """Регрессия: 0.140 - 0.090 в float даёт 0.05000000000000002 и ложный PASS."""
    low, high = iv.interval(0.140, 0.200, 0.010, 0.090)
    assert (low, high) == (Fraction(1, 20), Fraction(19, 100))
    assert iv.verdict(0.050, low, high) == "INDETERMINATE"
    assert iv.verdict(0.190, low, high) == "INDETERMINATE"
    assert iv.verdict(0.049999, low, high) == "PASS"
    assert iv.verdict(0.190001, low, high) == "FAIL"


def test_equality_at_exact_demand_threshold():
    for d in iv.DEMANDS:
        w = Fraction(d, 86400)
        ru = Fraction("0.140") - w
        assert iv.verdict(w, *iv.interval(0.140, None, 0, ru)) == "INDETERMINATE"


def test_missing_bounds():
    assert iv.interval(None, 0.2, 0.0, 0.1)[0] == 0
    assert iv.interval(0.2, None, None, 0.1) == (Fraction(1, 10), math.inf)
    assert iv.interval(0.2, 0.3, None, 0.1)[1] == Fraction(3, 10)


def test_every_month_is_complete():
    days = {}
    for month, _, n in iv.load():
        days[month] = days.get(month, 0) + n
    assert len(days) == 48
    for month, n in days.items():
        year, mm = map(int, month.split("-"))
        assert n == calendar.monthrange(year, mm)[1], month


def test_three_full_winter_seasons():
    rows = iv.load()
    for first, last, qmin in [("2020-11", "2021-03", 0.36), ("2021-11", "2022-03", 0.48),
                              ("2022-11", "2023-03", 0.21)]:
        part = [(q, n) for m, q, n in rows if first <= m <= last]
        assert sum(n for _, n in part) == 151
        assert min(q for q, _ in part) == qmin


def test_relation_to_a2_on_synthetic_grid():
    """Синтетика: точный отбор W > 0. Вне случая NORM вердикты 8.3.2 и A2 совпадают;
    в случае NORM принцип 8.3.2 не даёт PASS, но может дать FAIL при W > u."""
    import a2_winter_minimum as a2

    ranges = [(a, b) for a in range(7) for b in range(a, 7)]
    norm_fail = 0
    for (ql, qu), (rl, ru), w in itertools.product(ranges, ranges, range(1, 8)):
        row = {"month": 1, "Q_nat_lo": ql, "Q_nat_hi": qu, "Q_min_lo": rl, "Q_min_hi": ru,
               "W_div_m3": w}
        old = a2.assess_month(row)
        new = iv.verdict(w, *iv.interval(ql, qu, rl, ru))
        if old.cause == "NORM":
            assert new in ("FAIL", "INDETERMINATE")
            norm_fail += new == "FAIL"
        else:
            assert new == old.verdict, (row, old, new)
    assert norm_fail > 0
